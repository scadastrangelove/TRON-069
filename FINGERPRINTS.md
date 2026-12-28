# Passive and active fingerprinting

Public research edition, updated 28 December 2026. Fingerprints describe response behavior
and implementation families. They are not vulnerability tests or affected-device
counts. The shipped collector reads Shodan Count; it does not perform these active
experiments. The separate probe implementation is not included.

## easycwmp source comparison

The research compared 44 release tags in the
[upstream easycwmp repository](https://github.com/pivasoftware/easycwmp), through
1.8.6. The realm `realm@easycwmp` and opaque marker
`328458fab28345ae87ab3210a8513b14eff452a2` were stable across that comparison.
These markers identify a family, not a patch release. A changed marker can support
a fork hypothesis, but configurable or copied responses require additional evidence.

The October 13 review checked these distinctions directly in the upstream
[1.6.2 handler](https://github.com/pivasoftware/easycwmp/blob/EasyCwmp-1.6.2/src/http.c)
and [1.7.0 handler](https://github.com/pivasoftware/easycwmp/blob/EasyCwmp-1.7.0/src/http.c):

| Observation | 1.6.2 reference | 1.7.0 reference |
| --- | --- | --- |
| TCP write side closed with FIN before sending request bytes | Closes without an HTTP response | 409 Conflict |
| `Connection: close` on a successful Connection Request response | Absent in inspected code | Present in inspected code |
| Configurable Basic Connection Request mode | Not present in inspected code | Present |

In 1.6.2, EOF leaves the read loop through the error path and closes the socket.
In 1.7.0, the empty-buffer branch emits 409. Both handlers use uloop; the
distinction is a handler revision. A 401 response can occur in both releases
after request processing. A 200 response alone does not establish unrestricted
Connection Requests, and no response can also mean an older handler, a timeout
or filtering. Forks, patches and proxies can alter these behaviors. No
fingerprint for every patch release in 1.7.0–1.8.6 was established.

## Historical operator-authorized scan — 7 October 2026

The research log records 29,007 targets checked within an authorized operator
scope in approximately 13 minutes. 19,392 accepted a TCP connection. Of 18,662
easycwmp-associated responders, 18,657 returned 409, four returned 401, and one
returned an unexpected 500. The four 401 records also contained the easycwmp
realm in the saved banner evidence; their versions remain unclassified.
Median recorded latency was 277 ms.

This is a dated scoped experiment, not an Internet-wide version census. Missing
responses do not establish implementation absence, and neither response class
establishes vulnerability. Addresses, credentials and raw operational records are
not distributed. The result is retained as research prose, separately from current
Shodan counts; it cannot be refreshed by the Count collector.

## Registry and query fingerprints

[TR-PARK-REGISTRY.md](TR-PARK-REGISTRY.md) lists the current signature queries and
service roles. [data/collection-queries.json](data/collection-queries.json) keeps
variant queries separate from parent lines. [METHOD.md](METHOD.md) explains
overlap, sampling and attribution limits. No new vulnerability findings or their
reproduction details are part of this public fingerprint collection.

<a id="tplink-works-lineage"></a>
## TP-Link handler and Works Systems openagent lineage

Reviewed 11 November 2026. The `tr069 http server` signature has two attribution
layers: an inspected TP-Link Archer VR1600v V2 firmware image anchors the device
vendor, and its connection-request handler belongs to the Works Systems
openagent code family. This extends the Works Systems component evidence beyond
the separately identified [OneAgent TR family](DEANON-TR069CLIENT.md#public-evidence).

The inspected `/usr/bin/cwmp` is a 124,256-byte MIPS binary with SHA-256
`2aa70f71350cdc59606e3d10ef7b0ce25b85d1eedd3a4058f42ef6b45774fc28`.
The [official V2 download page](https://www.tp-link.com/au/support/download/archer-vr1600v/v2/)
provides build `0.1.0 Build 260317 Rel.7757n`. The attribution catalog links its
archive; the hash above identifies the extracted client, not the archive.

The [pinned openagent-2.0 source](https://github.com/nist/DIR-615/blob/272e8bbe56907d3d89e8409f4de1552b63055823/GPL_Source_Code/src/AthSDK/apps/openagent-2.0/src/tools/conn_req_server.c)
carries the 2006–2007 Works Systems copyright. The public fingerprint comparison
uses the following markers, alongside the recorded disassembly review:

| TP-Link binary marker | File offset | Corresponding GPL source marker |
| --- | --- | --- |
| `tr069 http server` | `0x18c0c` | TP-Link response brand |
| `verifyConnReq` | `0x18dcc` | `verify_conn_req` |
| `parseFirstLine` | `0x18ddc` | `parse_first_line` |
| `parseAuthorizationLine` | `0x18b08` | `parse_authorization_line` |
| `Vary: accept-language` | `0x18cb8` | Same header in the 401 template |
| `Accept-Ranges: bytes` | `0x18ccf` | Same header in the 401 template |

The function names correspond after conversion from camelCase to underscores;
they are not byte-identical spellings. The combined evidence identifies the
handler lineage. A matching banner alone does not identify an Archer model or
the OEM of every indexed endpoint.

The main Shodan query remains `"tr069 http server"`, without a port restriction.
It already includes matches on 7547, 58000, 7548, 8001 and other ports. Country
and organization facets are collected in every full snapshot. Historical FOFA
measurements remain in the [dated index comparison](CROSS-INDEX.md); they are
not merged into Shodan counts. Country/operator and country/port observations
do not by themselves establish a joint operator–port association.

<a id="attribution-review-20261111"></a>
## Attribution-to-atlas review — 11 November 2026

The review reconciled the research notes with the public line cards, news and
source catalog:

| Finding | Atlas integration |
| --- | --- |
| TP-Link handler → Works Systems openagent | Vendor and component distinguished; reproducible evidence above, source catalog and four-language news |
| ZTE handler generations | The code-lineage finding from [NOTES §9.34](NOTES.md#section-9.34) is now in both line cards |
| OpenACS search quality | [NOTES §9.43](NOTES.md#section-9.43) explains unrelated/unconfigured services; removed the stale fixed count |
| ACSSimTool deployment context | Country and organization evidence added with a fixed snapshot date; original supplier still unknown |
| Broadcom CMS tr69c and WPS component co-presence | Already included in the IgdAuthentication card and 1 November news |
| DSLForum Apache response profile | Count query already collected on 1 November; offline Date/header profiling remains a separate task |
| RomPager and mini_httpd | All-port lines and port/version slices already present; see [legacy HTTP coverage](LEGACY-HTTP.md) |

ACSSimTool's [1 November country facets](data/mapdata/snapshot-20261101-155821/acssimtool.json)
include Spain, the United Kingdom, Australia and Thailand. The
[Spain organization facets](data/mapdata/snapshot-20261101-155821/org-drill/acssimtool--ES.json)
include Adamo. These describe indexed deployments; they do not identify the
original software supplier.

Two proposed additions still need a reproducible public evidence bundle before
promotion: the three-build IgdAuthentication template comparison (exact source
revisions and binary hashes), and the Askey HGU → Telefónica ACS relationship
(model/version, public source and a redacted configuration excerpt). The first
would extend an existing component attribution; the second would add a graph
edge. The current records retain their existing evidence levels. Gateway/TIM
and the Askey candidate for the DSLForum response class remain unresolved.

<a id="specimen-review-20261111"></a>
## Specimen inventory review — 11 November 2026

[The specimen catalog](SPECIMENS.md) separates a sample's result from the
completeness of its public evidence. Existing pinned sources and hashes are
reused from the attribution catalog. Image findings documented in public
research notes retain that provenance when the original download link or
binary hash is still missing.

The researcher's 11 November inventory also reports Sky SR102 as a tr69c
comparison sample, EG8145V5 alongside HG8145V5, a partially parsed Arcadyan
ARV7519RW22 BRN container, and a negative fingerprint search in one Speedport
W723V firmware. These entries preserve reported leads and their missing
metadata. They do not create new component attributions or model counts.
For C1000Z/C1100Z, the published component-co-presence finding is retained;
the additional identical-CR-template comparison needs exact source revisions
and binary hashes. The Gateway/TIM question remains open.

<a id="matching-precedence"></a>
## Specific signatures and generic toolkit matches

When one response matches both a distinctive realm and a generic toolkit banner,
use the specific realm for its primary classification and retain the toolkit as
a secondary observation. For example, a response carrying `Sagemcom TR-069` or
`realtek.com.tw` should not lose that evidence merely because it also advertises
gSOAP. A first-match classifier must evaluate those specific rules before a broad
gSOAP fallback. Independent detectors should retain all matched signatures.

This is a classification rule for an observed response, not a way to deduplicate
Shodan totals. Atlas queries remain independent and may overlap. The aggregate
data do not measure every intersection, so no overlap count is inferred here.

A generic gSOAP banner identifies a toolkit. It does not by itself establish a
TR-069 endpoint, a CPE role, or a manufacturer. The atlas therefore labels the
broad gSOAP line as mixed; the separately identified Telefónica frontend is ACS.
An observed version string is recorded at its advertised precision: `2.7` is not
an exact patch version, and a version label alone is not a vulnerability result.

<a id="dslforum-cpe-management"></a>
## DSLForum CPE Management across operator deployments

The display name is now **DSLForum CPE Management**; stable ID
`dt-speedport-sdk` and query `"DSLForum CPE Management"` are preserved.
The old name implied a supplier and a Deutsche Telekom boundary that the
response evidence does not establish. Research records include German 7547
and 7170 populations, Singtel in Singapore on 8085, and a legacy BT/EE context
in the United Kingdom on 8085. These are follow-up scopes, not model labels.

The challenge parameter order differs from the
[Broadcom tr69c anchor](DEANON-IGDAUTH.md#public-evidence). A generic Apache
banner, a search engine's product tag and an RFC example constant do not
resolve the supplier. The previous shared-SDK inference from the constant
alone remains withdrawn. The [cross-index note](CROSS-INDEX.md#follow-ups)
records the research counts separately from current Shodan measurements.

<a id="apache-response-profiles"></a>
## Apache-branded response profiles

The `dslforum-apache-401` collection variant combines the DSLForum realm text,
`Server: Apache` text and HTTP status 401 across all ports. Country, organization,
ASN and port facets describe this subset of the existing DSLForum line. Search
terms can also match composite banners; this is a response-query cohort, not
proof of Apache httpd, a hardware supplier or a separate device population.

The 1 November 2026 review of the saved classifier corpus found two DSLForum
responses without `Date` and one with it. All three inspected openagent/DigAuth
responses carried `Date`. These small regression samples establish template
variation, not fleet-wide percentages. The Works Systems attribution is grounded
in [source and response-template evidence](DEANON-TR069CLIENT.md), independently
of the Date header.

Header-profile analysis must parse complete saved header blocks, retain header
order and distinguish an absent field from an incomplete capture. Body content
may be stored separately from Shodan's banner text. Neither a missing Date text
search term nor a missing captured body establishes the corresponding wire
behavior. The all-port Count query is collected daily; header-presence profiles
remain a separate sample-analysis task.

<a id="gateway-port-scopes"></a>
## Gateway realm on alternate ports

The main atlas line retains `port:7170 realm="Gateway"`. UK:1024 and
Canada:10001 are separate research variants, prompted by Vodafone and Bell
operator contexts in the second index. A common realm does not prove a shared
implementation; different ports do not prove different implementations.

TIM:7170 attribution remains unresolved. The inspected TIM image used 51007
and did not contain the observed realm. A sibling binary cannot close that
gap; see [ACS-HUNT.md](ACS-HUNT.md). The query catalog preserves the 51007
control and adds the two alternate-port country slices.

<a id="cli-build-classes"></a>
## Companion CLI service: deployment and build classes

The [13 October record](data/mapdata/snapshot-20261013-160503/tr069-client-cli-server-netcore.json)
has 1,861 matches, all on port 1234, the inspected component's compiled default.
The [10 October record](data/mapdata/snapshot-20261010-102121/tr069-client-cli-server-netcore.json)
has 1,855: Serbia contributes 137 matches associated with Telekom Srbija
(AS8400). The CLI handler is a CPE companion service, not an ACS endpoint.
Port observations do not reveal which settings an operator changed.

Sampled deployments in China and Serbia expose a fuller route set than the
sampled US fixed-wireless builds. Route presence distinguishes those inspected
builds; it does not classify every device in a country. Route names, operational
records and security findings are excluded. The catalog adds explicit port-1234,
Serbia and AS8400 scopes for dated passive follow-up.

<a id="sample-literal-checks-20261121"></a>
## Literal checks on two CPE executables (21 November 2026)

An exact ASCII search of the Sercomm RV6699 v4-RT `usr/bin/cwmp` found
neither `Sercomm CPE Authentication` nor `TR069 Client`. A separate search
of the ZTE F670L V9.0.11P1N40 `cspd` found neither `cpe@zte.com` nor
`CPE-SERVER/1.0`. Both tests covered a single extracted executable. Other
processes and configuration files can supply the strings seen on the wire.

The [specimen inventory](SPECIMENS.md) records the SHA-256 for each file.
The P1N40 check concerns a different build from the earlier F670L P1N36 image.
Later results: the [Sercomm response template](#sercomm-response-layout) and the
[P1N40 `httpd` check](#zte-status-line), both added on 26 December.

<a id="archer-vr-three-builds"></a>
## Works Systems HTTP markers in three Archer VR builds

The November 21 check repeated the VR1600v V2 comparison on official
[VR1600v V1 AU](https://www.tp-link.com/au/support/download/archer-vr1600v/v1/)
and [VR600v V2 EU](https://www.tp-link.com/it/support/download/archer-vr600v/v2/)
images. Each shipped `/usr/bin/cwmp` contains `tr069 http server`,
`Vary: accept-language` and `Accept-Ranges: bytes`. The specimen cards link
to the exact archives and record the SHA-256 of the extracted executable.

| Official firmware | Build | Executable size | Archive SHA-256 |
| --- | --- | ---: | --- |
| Archer VR1600v V1 AU | 260318 | 134,092 bytes | `a4bc6a855183d0e167de5440912c5f6ac743a14563c7bba5a043426a89345d10` |
| Archer VR600v V2 EU | 220112 | 119,588 bytes | `eca9c732097cdc620043e136e6a8e77705b0be26de2f6648771e5b77e30ad22d` |

The GPL distribution can include other TR-069 clients from the chipset SDK.
Attribution here follows the executable extracted from the distributed firmware.
The three builds share a single registry query.

<a id="tplink-reply-uniformity"></a>
### One reply form, and what is still missing

On 25 December 2026 (UTC) all 2,387,470 matches for `"tr069 http server"` also
contained `Content-Length: 15`; excluding that text returned none. The same form
appears at TPG, WindTre, Sky, SFR and StarHub, so no operator stands out as a
carrier of different code. The nmap-derived
[FingerprintHub rule](https://github.com/0x727/FingerprintHub/blob/43c34187ad83546fb766c6234772cce7acc673b9/service-fingerprint/get-request/http/4088900625.yaml)
also labels this reply TP-Link. This supports one implementation. It does not
prove that every device is a TP-Link product.

An unpacked public
[SFR NB6VAC image](https://github.com/nflatrea/neufbox-nb6/tree/e73d189032ce04f39b7ad5fe158eda827308d476)
lists no file named after TR-069 or CWMP. We have not inspected a TP-Link image
for SFR, Sky, TPG or StarHub.

<a id="windtre-tplink-images"></a>
### WindTre images contain the same client

Reviewed 26 December 2026. TP-Link publishes images reserved for WindTre for
[XX800v](https://www.tp-link.com/it/support/download/xx800v/),
[VX830v](https://www.tp-link.com/it/support/download/vx830v/) and
[XB432v](https://www.tp-link.com/it/support/download/xb432v/). All three contain
`/bin/cwmp` with the `tr069 http server` response:

| Official image | Build | Platform | Executable size | Archive SHA-256 |
| --- | --- | --- | ---: | --- |
| [XX800v](https://static.tp-link.com/upload/firmware/2026/202604/20260408/XX800v_1.0_WI_20231031.zip) | 20231031 | Broadcom BCM963xx, 32-bit ARM | 319,116 bytes | `54bbbcc2161c6d4edae20ddeb8ef16aa60960a5dcf79ab248e16866ac61fc360` |
| [VX830v](https://static.tp-link.com/upload/firmware/2026/202603/20260324/VX830v_1.0_WI_20250703.zip) | 20250703 | MediaTek MT7986, 64-bit ARM | 1,218,256 bytes | `388922c282b67bbfe4498dbbba5c57e2bb63cbf9e0ebbe51f102193ecea25ccc` |
| [XB432v](https://static.tp-link.com/upload/firmware/2026/202604/20260408/XB432v_1.0_WI_20250919.zip) | 20250919 | Airoha AN7551, 64-bit ARM | 1,185,392 bytes | `7830cebca382f12fb572a057c4e97e45433fffcf95ca0fff2bf51f8e0e3de0a9` |

The response format is the same in all three executables:

```http
HTTP/1.1 %d %s
Date: %s
Server: %s
Content-Length: %zu
Connection: close
Content-Type: text/plain; charset=ISO-8859-1
```

Each file also contains the 15-byte body `File not found` with a line feed. This
matches the 404 reply seen on the network, including header order and body
length. All 17 replies of this line in the 8 October sample have that form;
four of them came from the WindTre network.

The functions `parseFirstLine`, `parseAuthorizationLine` and `verifyConnReq`, and
the `Vary` and `Accept-Ranges` headers in the 401 template, are also present. They
connect these builds to the [openagent handler](#tplink-works-lineage) found in
the Archer VR images.

The images are encrypted. Their container format is
[publicly documented](https://github.com/hitech95/openwrt_tplink_vx830v_rbctrl-dsl/blob/6f7792ee56260987f23999dcf188b6255a301e98/docs/firmware_encryption.md), and we unpacked them offline with that method. The
TP-Link signature on each image verified against a public key from TP-Link's
unencrypted VX230v firmware. We do not redistribute firmware or keys.

This anchors the WindTre slice to TP-Link firmware. It does not show which model
answers at a given address, and other suppliers' devices with the same client
remain possible.

<a id="netcwmp-lineage"></a>
## CWMP-Agent and TR069Agent: one netcwmp source file

Reviewed 26 December 2026. The `CWMP-Agent` and `cwmpd / TR069Agent` lines were
separate, and the second was labelled Intel UGW. Both responses are defined in
one file of the open-source CWMP client netcwmp,
[`cwmpd/src/httpd.c`](https://github.com/netcwmp/netcwmp/blob/c0f7cb0d9ebf7178f96c705741ac137d6c9ba16f/cwmpd/src/httpd.c#L35-L42)
(SHA-256 `6c56ed4959007e142277c1e7d212e093e0b07cb5f8ca90da4eca1a88d50d8ad1`).

| Source element | Observed response | Result |
| --- | --- | --- |
| Line 35: default realm `cwmpd` | `realm="cwmpd"` | Same |
| Line 41: 400 response with `Server: CWMP-Agent`, `Connection: close`, `Content-Length: 5` | Orange Tunisie and HKT responses | Status line and headers identical |
| Line 42: 401 response with `Server: TR069Agent`; order `qop`, `nonce`, `opaque`, `realm` | First observed 401 variant | Same order; deployed responses add commas |
| Not in this revision | Second 401 variant: `realm`, `qop`, `nonce`, `opaque`, `algorithm` | Modified build |

This connects two lines to one code family. It also explains why unrelated
operators return the same 400 response. The device makers remain unknown. We
found no public evidence for the Intel UGW label and removed it.

On 11 December the two queries returned 29,600 and 27,524 matches. They catch
different responses of the same client, so the numbers must not be added.

<a id="sercomm-response-layout"></a>
## One response layout behind Sercomm, TIM and Arris realms

Reviewed 26 December 2026. Two inspected Sercomm clients contain the header
template and Digest format that appear under several differently named realms:

```http
HTTP/1.0 401 Unauthorized
Content-type: text/html
Date: <date>
Connection: close
WWW-Authenticate: Digest realm="<name>",nonce="<decimal>",algorithm="MD5",qop="auth"
```

The lowercase `type` in `Content-type`, the missing `Server` header, and a
challenge without spaces after commas make the combination recognizable.

| Inspected file | Size | SHA-256 | Header template | Digest format |
| --- | ---: | --- | --- | --- |
| Sercomm RV6699 v4-RT, `usr/bin/cwmp` | 485,132 | `1571cb63f796969bbcd3fd954eefff64f1a0dd5359d44a75eb3bf0be816eb175` | `0x67a00` | `0x67a50` |
| Sercomm RV6688v2-MTS-3346, `cwmp` | 478,756 | `fed4b53c3089d869f576f773b2f42253edd435a7323725e238068dc6e10fbab3` | `0x65f90` | `0x65fd0` |

| Observed realm | Main context | Layout |
| --- | --- | --- |
| `Sercomm CPE Authentication`, `SERCOMM CPE Authentication` | Panama, South Africa, Chile, Jamaica, Puerto Rico | Matches RV6688v2 |
| `TI CPE Authentication` | Telecom Italia, port 7170 | Matches RV6688v2 |
| `Arris CPE Authentication` | Charter, United States | Matches RV6688v2 |
| `Authentication` | Two UAE records in the 8 October sample | Matches RV6688v2 |
| `Gateway` | Telecom Italia, port 7170 | Close to RV6699; see below |

The realm is a configured value in the inspected client. That explains why the
RV6699 file contains no `Sercomm CPE Authentication` string. A shared layout
links the software. It does not show who made a TIM or Charter device.

The `decimal-nonce class` line catches the same layout on port 7547. In the
300-record sample of 8 October 2026, eleven responses used it: eight with a
Sercomm realm, two with `Authentication` and one with the Arris realm. The
sample was not random, so these numbers are not fleet shares. The operator
profiles of this line and the Sercomm line are also close (cosine similarity
0.90 on square-root counts, 11 December snapshot).

Do not read changes in the `decimal-nonce class` count as growth. The query ends
in a two-digit value, and Shodan does not match it as a strict prefix. On
26 December the same query with 16, 19 or 55 in that position returned between
12,000 and 48,000 matches, mostly in the same countries. The line's own count
moved from 27,465 to 48,093 between the 11 and 25 December snapshots.

**Gateway remains a hypothesis.** The RV6699 file can replace `close` with
`keep-alive` and add a lowercase `Content-length: 0` after the challenge. The
saved Gateway responses have both features. They announce HTTP/1.1, while the
inspected file writes HTTP/1.0. Gateway and TI CPE Authentication also share an
operator profile (0.985), which is expected for two TIM lines and adds little.
A Sercomm image from TIM with the `Gateway` realm would settle the question.

On 25 December 2026 (UTC), `port:7170 "Gateway" "keep-alive"` returned 61,932
matches and the same query without `keep-alive` returned 27. The option is
therefore a stable part of the response and not a feature of the saved sample.

<a id="authentication-realm-count"></a>
**The `Authentication` realm is not a UAE line.** The query
`"Digest realm=\"Authentication\",nonce="` returned 411,836 matches, because it
also finds the longer Sercomm, TI and Arris realms. With
`-"Sercomm CPE" -"TI CPE" -"Arris CPE"` added it returned 6,724, led by the
Netherlands (2,658), Germany (2,239) and the United Kingdom (1,142). This is an upper bound: other longer realms may remain. The two
UAE responses match the layout but do not form a national population.

**Westell Secure is not part of this group on current evidence.** Public
[service fingerprints](https://github.com/0x727/FingerprintHub/blob/43c34187ad83546fb766c6234772cce7acc673b9/service-fingerprint/get-request/http/2030433574.yaml)
describe a different header block for that realm: `401 Not Authorized` and
`Server: WSTL CPE 1.0`. The atlas has no saved response from the 2,305 current
matches, mostly at Telstra, so the present build still needs a check.

<a id="gsoap-digest-layout"></a>
## Realtek and Sagemcom: the gSOAP Digest plugin

Reviewed 26 December 2026. Both lines use a challenge generated by the HTTP
Digest plugin of gSOAP: `realm`, `qop`, `nonce`, `opaque`, with a 20-character
nonce and an 8-character opaque value.

| Source or line | `qop` | Other details |
| --- | --- | --- |
| [gSOAP 2.7 `httpda.c`](https://github.com/larrylart/Unimap/blob/503c045dc3584e57ef95357ae97878828d343357/lib/gsoap-2.7/gsoap/plugin/httpda.c#L272) | `auth,auth-int` | No `algorithm` |
| Sagemcom line | `auth,auth-int` | No `algorithm`; `Server: gSOAP/2.7` |
| [Realtek SDK `httpda.c`](https://github.com/vankel/rtl819x-SDK/blob/09d81d0b4aeb089064563a9457f356ecddb6f3b9/rtl819x/users/cwmp-tr069_v2/gsoaplib/soapcpp2/plugin/httpda.c#L282) | `auth` | No `algorithm` |
| Realtek line | `auth` | No `algorithm`; `Server: gSOAP/2.7` |
| gSOAP 2.8.144 | `auth,auth-int` | Starts with `algorithm=MD5` |

The Realtek SDK also defines the realm itself:
[`CWMP_HTTP_REALM "realtek.com.tw"`](https://github.com/vankel/rtl819x-SDK/blob/09d81d0b4aeb089064563a9457f356ecddb6f3b9/rtl819x/users/cwmp-tr069_v2/cwmpClient/porting.c#L30).
The realm and the changed `qop` together tie this line to the SDK. For Sagemcom,
the layout identifies the toolkit and only the realm names the company. The
`algorithm` field separates newer gSOAP builds from the 2.7 layout.

<a id="kt-shared-layout"></a>
## Korea Telecom: ktcems.com and qacafe

Reviewed 26 December 2026. Saved responses from the two lines differ only in
the realm:

```http
HTTP/1.1 401 Authorization Required
Content-Length: 0
WWW-Authenticate: Digest realm="<name>", nonce="<16 hex characters>", qop="auth"
```

In the 11 December snapshot Korea Telecom accounts for 25,604 of the 25,766
Korean `ktcems.com` matches and 21,576 of the 21,904 Korean `qacafe` matches.
A shared client with two configured realms is the likely explanation. The word
`qacafe` is the name of a test-tool company; it does not show that CDRouter runs
on these devices. No client binary has been inspected.

<a id="kt-plain-401"></a>
### A larger class: 401 without a challenge

Most Korean HTTP responses on port 7547 carry no challenge at all:

```http
HTTP/1.1 401 Unauthorized
Date: <date>
Content-length: 0
```

The query `port:7547 country:KR "HTTP/1.1 401" "Content-length: 0"
-"WWW-Authenticate"` returned 2,556,001 matches on 25 December 2026 (UTC), of
which 2,555,968 were in the Korea Telecom network. Another 61,627 Korean 401
responses did carry a challenge. All 35 Korean records in the 8 October sample
have the form shown above and differ only in the date.

This is one response class at one operator. A 401 without a challenge does not
follow the HTTP specification and names neither a protocol nor a product. Port
7547 suggests connection-request handling, but no client has been inspected. The
class is documented here and is not added to the map as a TR-069 line. The same
query outside Korea returned 14,354 matches with no comparable concentration.

<a id="zte-status-line"></a>
## ZTE: the opaque value does not separate generations

Reviewed 26 December 2026. The backlog asked whether the ZTE matcher should
split by generation on the fixed opaque value. It should not.

| Inspected `httpd` | SHA-256 | Status line in the 401 template | Opaque source text |
| --- | --- | --- | --- |
| H108N, FV251T6TR1 | `ed2d28b7557ce5f4ced8d4ba46574e188953d383a075dd9e373da915160bfb91` | HTTP/1.0 | Present |
| F670L, V1.1.20P3N4D | `3be6b7b52b74f6dfde40349247aa192df80eefad17a95037cf1ebfd601a5438b` | HTTP/1.0 | Present |
| F670L, V9.0.11P1N36 | `32c46786a1dcc545a90a828a55483eb88bb9034fe0d9b4185da8b416e6ea4109` | HTTP/1.1 | Present |
| F670L, V9.0.11P1N40 | `4ebc140ecc3458fb8fc0e1ca7c8165a52e70648c37bff66125949c0ebd820398` | HTTP/1.1 | Present |

The source text is `Opaque string for ACS Authentication`. Its Base64 form is
the opaque value on the wire. The 8 October sample contains it in three HTTP/1.0
responses and one HTTP/1.1 response with the `cpe@zte.com` realm. The status
line can describe the handler, but it is not a clean generation marker: the
`cspd` process of the older H108N image contains an HTTP/1.1 template.

This also completes the 21 November result for V9.0.11P1N40. That search covered
`cspd` and found neither ZTE marker. The `httpd` file of the same build contains
both `CPE-SERVER/1.0` and `cpe@zte.com`. No response from an F670L on port 58000
has been checked yet.

<a id="oktopus-dhonomos"></a>
## Oktopus and Dhonomos: two open-source controllers

[Oktopus](https://github.com/OktopUSP/oktopus) and
[Dhonomos](https://github.com/pdh0085/dhonomos) are open-source servers that
manage devices over both TR-069 and USP. The markers below come from their source
code. Counts are Shodan matches from 28 December 2026.

| Part | Marker | Source | Matches |
| --- | --- | --- | ---: |
| Oktopus web console | Icon hash `-577291962` | [favicon.ico](https://github.com/OktopUSP/oktopus/blob/b2cec2c2c97884e7f5376f61c41afbd558138465/frontend/public/favicon.ico) | 20 |
| Oktopus web console | Page title `Oktopus \| Controller` | [_app.js](https://github.com/OktopUSP/oktopus/blob/b2cec2c2c97884e7f5376f61c41afbd558138465/frontend/src/pages/_app.js) | 5 |
| Oktopus ACS | `Server: Oktopus` | [cwmp.go](https://github.com/OktopUSP/oktopus/blob/b2cec2c2c97884e7f5376f61c41afbd558138465/backend/services/acs/internal/server/handler/cwmp.go) | 1 |
| Dhonomos ACS | Default Digest realm `dhonomos` | [server.rs](https://github.com/pdh0085/dhonomos/blob/a352bec88ce046ecd44b316ef880a8ed6bb09036/crates/cwmp-server/src/server.rs) | 0 |

The icon finds more consoles than the title. The current console draws the page,
including its title, only after a script runs in the browser, so the HTML that
Shodan saves often has no title. All 20 icon matches are Next.js pages, the
framework the console is built with, and all five title matches are among them.

The ACS adds a version to its `Server` header. In the source it is the constant
`1.0.0`, so it does not show which release is running.

These markers name the software. They do not show how a server is configured. An
ACS that listens only inside an operator network will not appear in these counts.

<a id="challenge-layouts"></a>
## Challenge layouts side by side

Parameter order, spacing and field length help to group responses. None of them
identifies a family alone. Use the full row, and prefer a distinctive realm when
one is present.

| Family | Status line | Parameter order | Nonce format | Opaque |
| --- | --- | --- | --- | --- |
| Sercomm layout | HTTP/1.0 401 Unauthorized | realm, nonce, algorithm, qop; no spaces | Decimal | None |
| Gateway realm | HTTP/1.1 401 Unauthorized | realm, nonce, algorithm, qop; no spaces | Decimal | None |
| KT layout | HTTP/1.1 401 Authorization Required | realm, nonce, qop | 16 hex | None |
| KT class without a challenge | HTTP/1.1 401 Unauthorized | No challenge | None | None |
| gSOAP 2.7 plugin | HTTP/1.1 401 Unauthorized | realm, qop, nonce, opaque | 20 hex | 8 hex |
| ZTE | HTTP/1.0 or HTTP/1.1 | realm, qop, nonce, opaque, Algorithm | 32 hex | Fixed Base64 text |
| netcwmp-derived, first variant | HTTP/1.1 401 Unauthorized | qop, nonce, opaque, realm | 32 hex | Empty |
| netcwmp-derived, second variant | HTTP/1.1 401 Unauthorized | realm, qop, nonce, opaque, algorithm | 32 hex | 8 hex |
| YapsieWorld | HTTP/1.1 401 Unauthorized | realm, qop, nonce, opaque | 32 hex | 32 hex |
| DSLForum | HTTP/1.1 401 Unauthorized | realm, algorithm, qop, stale, nonce, opaque | 32 hex | 32 hex |
| Broadcom tr69c | HTTP/1.1 401 Unauthorized | realm, domain, nonce, qop, algorithm, opaque | Base64 | Fixed 31 characters; [a second form omits it](DEANON-IGDAUTH.md#responses-without-opaque) |

The rows describe saved responses reviewed between October and December 2026.
They cover format only. See the [ranked hypothesis table](FINGERPRINT-HYPOTHESES.md)
for the questions behind them and the evidence still missing.
