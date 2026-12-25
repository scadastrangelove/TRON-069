# EasyCwmp 1.8.6 security advisory

Published 22 November 2026 by Sergey Gordeychik, SCADA StrangeLove.
[Technical details](#technical-details) were added on 26 December 2026. No fixed version is
available: on 25 December, the latest upstream commit was still the reviewed one.

The research covered EasyCwmp 1.8.6 at upstream revision
[`6094b86`](https://github.com/pivasoftware/easycwmp/tree/6094b8676bf59e25277958a8291d8fc673251311).
Integrators should review their firmware's actual build, configuration and patches.

## How the agent establishes trust

The Auto Configuration Server (ACS) is authorized to manage the device.
That trust depends on the device authenticating its peer. In the reviewed
configuration, certificate verification is disabled by default. Changing the
ACS URL to HTTPS alone leaves verification disabled (#6). The HTTP client
also permits Basic authentication when the peer requests it (#3).

These findings have distinct consequences. Missing certificate verification
lets an active intermediary on the management connection impersonate the ACS.
Basic authentication can then expose the device's ACS login to that peer.
Impersonation changes the prerequisites for the parameter-handling and transfer
findings below. An operator assessing them must account for an on-path attacker
as well as compromise of the real ACS.

## Findings and operator action

The numbers follow the original report to the maintainer.

| Finding | Scope and impact | Action |
| --- | --- | --- |
| #1, #7, #8 · Management parameters and file transfers | Unsafe handling of ACS-supplied parameters can lead to command execution with the agent's privileges. The transfer paths also lack independent content integrity checks and handle transfer arguments unsafely. | Remove shell interpretation of management inputs, pass arguments separately, and verify the integrity and origin of updates before applying them. |
| #2 · Connection Request authentication | With the local Connection Request credentials unset, the listener accepts a request without authenticating the caller. This can trigger a management session. Example passwords are a separate configuration issue. | Reject connection requests until credentials are configured. Restrict management ingress and verify the rejection behavior on a representative device. |
| #3, #6 · ACS identity and credentials | The default settings allow an unauthenticated peer to be treated as the operator's ACS. Basic authentication can expose reusable credentials to that peer. | Require TLS chain and hostname validation. Verify rejection of an untrusted CA and a mismatched hostname. Restrict the authentication schemes allowed by the client. |
| #4 · Local privilege escalation | A local process can interfere with temporary files later consumed by a privileged operation. This path requires local access and works independently of ACS access. | Create temporary files exclusively inside a private directory with restrictive ownership and permissions. |
| #5 · Decoder bounds | The review identified an out-of-bounds read. Testing established the read only. Information disclosure, privilege escalation and code execution remain unproven for this finding. | Add bounds checks and cover the decoder with regression tests. |
| #9, #10 · Reliability | Startup can hang when a local dependency is unavailable. Some valid parameter strings fail to apply. The demonstrated consequences concern availability and correctness. | Bound startup waits and test round-trip handling of valid parameter strings. |

<a id="technical-details"></a>

## Technical details

Added 26 December 2026. File and line references point to revision `6094b86`.

Verification levels:

- **Reproduced.** We built that revision as an OpenWrt 23.05.5 (x86_64) package, changing only its build system. We ran it in isolation against a scripted ACS on loopback.
- **ASan.** We ran the function under AddressSanitizer in a test harness.
- **Code.** We reviewed the source without running this path.

| Finding | Attacker position | Verification | CVSS 3.1 |
| --- | --- | --- | --- |
| #1 · Command execution through SetParameterValues (CWE-78) | ACS, or on-path through #6 | Reproduced | 8.1 `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| #2 · Connection Request accepted without credentials (CWE-287) | Network access to TCP 7547 | Reproduced | 5.3 `AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:L/A:N` |
| #3 · ACS credentials sent with Basic on request (CWE-522) | On-path | Reproduced | 5.9 `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:N/A:N` |
| #4 · Privilege escalation through temporary files (CWE-377) | Local unprivileged process | Reproduced | 7.8 `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` |
| #5 · Out-of-bounds read in the Base64 decoder (CWE-125) | Network, Basic mode only | ASan | 3.7 `AV:N/AC:H/PR:N/UI:N/S:U/C:L/I:N/A:N` |
| #6 · ACS certificate unverified by default (CWE-295) | On-path | Code | 7.4 `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N` |
| #7 · Downloads applied without an integrity check (CWE-494) | ACS or on-path | Code | 8.1 `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| #8 · Unquoted transfer arguments (CWE-88) | ACS or on-path | Code | 4.8 `AV:N/AC:H/PR:N/UI:N/S:U/C:L/I:L/A:N` |

### #1 · Command execution through SetParameterValues

The script writes each ACS-supplied value inside double quotes to a command
file ([`common:687`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/functions/common/common#L687)). It later passes every line to `eval` as root
([`easycwmp.sh:422-424`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L422-L424)). The shell expands command substitution inside double quotes,
so a value containing it runs as a command. In a complete Inform and
SetParameterValues session, a harmless marker command ran as root. An ordinary
control value was applied normally.

### #2 · Connection Request authentication

The listener binds to all interfaces ([`http.c:208`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/http.c#L208)). It treats a request
as authenticated when the local username or password is missing
([`http.c:261-263`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/http.c#L261-L263)). In our test, an unauthenticated request received 401
with credentials set and 200 after we removed them. The shipped configuration
contains fixed example credentials ([`easycwmp:9-10`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/config/easycwmp#L9-L10)). An accepted request makes the
device open a session to its configured ACS.

### #3 and #6 · ACS identity and credentials

The client verifies certificates only when `ssl_verify` contains the exact
string `enabled` ([`config.c:228-232`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/config.c#L228-L232)). Otherwise it turns off peer
verification ([`http.c:77-78`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/http.c#L77-L78)). The shipped configuration omits this
option and uses an `http://` ACS URL. The client offers both Basic and Digest
([`http.c:65`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/http.c#L65)). When our test ACS requested Basic only, the device resent
its Inform with the ACS username and password in that header.

### #4 · Temporary files

The script uses two fixed paths in `/tmp` ([`easycwmp.sh:27-28`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L27-L28)). It runs one file as
root ([`easycwmp.sh:477-479`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L477-L479)) and evaluates the other line by line. It checks neither
ownership nor prior existence. A file planted by the `nobody` user was executed
by the root process. This finding matters where untrusted code runs locally.

### #5 · Base64 decoder

The lookup table has 255 entries ([`base64.c:18`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/base64.c#L18)) and is indexed by an
unsigned byte ([`base64.c:45`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/base64.c#L45)). Input byte 0xFF reads one byte past the
table. Before authentication, this code is reached when the Connection Request
listener uses Basic. Digest is the default.

### #7 and #8 · File transfers

The script downloads the supplied URL with `wget`
([`easycwmp.sh:293`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L293)). Depending on the file type, it passes the result to `sysupgrade`
or `uci import` ([`easycwmp.sh:358-383`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L358-L383)). No signature or hash is checked. Upload
credentials and the destination are expanded unquoted into a `curl` command
([`easycwmp.sh:317`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L317)), so spaces add arguments. The credentials are also visible in the
process list.

### #9 and #10 · Reliability

During startup the agent queries network interface status over ubus. If that
service does not answer, the call blocks and the Connection Request listener
([`easycwmp.c:330`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/src/easycwmp.c#L330)) never starts. The command pipe is read without
preserving backslashes ([`easycwmp.sh:532`](https://github.com/pivasoftware/easycwmp/blob/6094b8676bf59e25277958a8291d8fc673251311/ext/openwrt/scripts/easycwmp.sh#L532)), so values containing a double quote or a
backslash fail to apply.

## Changes for integrators

- Use an `https://` ACS URL, set `ssl_verify` to `enabled` and ship a CA bundle. Set `CURLOPT_SSL_VERIFYHOST` to 2 explicitly and restrict `CURLOPT_HTTPAUTH` to Digest.
- Set unique Connection Request credentials on each device. Restrict TCP 7547 to the ACS address range.
- Pass parameter values as arguments and remove `eval`. Read the command pipe with `read -r`.
- Create temporary files with `mktemp` in a directory writable only by root.
- Quote every expansion in the transfer functions. Verify a signature before applying an image or configuration.
- Extend the Base64 lookup table to 256 entries.
- Plan a move to a maintained TR-069 client. The latest upstream commit is from December 2019.

## Independent report

On 14 November 2026, ojaneri published
[issue #56](https://github.com/pivasoftware/easycwmp/issues/56) in the upstream
repository. It independently describes the SetParameterValues command injection
(#1) and the lack of destination checks on Download and Upload URLs. The second
topic is outside our report. The author requested CVE IDs from MITRE. On
25 December the issue listed no assigned identifiers.

## Coordination

- **8 October 2026.** The reporter sent the findings to Piva Software and proposed a 45-day coordination window. The general contact mailbox returned SMTP 550 (mailbox unavailable).
- **10 October.** The reporter forwarded the report to the vendor's sales contact.
- **21 October.** CERT/CC declined to assign CVEs or coordinate the case (VU#937703).
- **14 November.** An [independent report](https://github.com/pivasoftware/easycwmp/issues/56) of the command injection appeared in the upstream issue tracker.
- **22 November.** The reporter published this advisory and sent the maintainer a final notice giving **1 December 2026** as the publication date for the technical details. As of 22 November, the reporter had received no vendor response or confirmation of a fix.
- **26 December.** The reporter added the technical details, later than the date announced in November.

This is an independent project advisory. The reviewed source revision is the
scope of the report. Operators can use the checks above to assess their own
firmware and backports.
