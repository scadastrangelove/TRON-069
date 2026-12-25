# IgdAuthentication: Broadcom CMS tr69c

Public fingerprint review, 15 October 2026.

The `IgdAuthentication` response family is attributed to the Broadcom CMS
`tr69c` client. A public ZyXEL VMG1312-B10A build tree supplies a reproducible
binary anchor: the realm, challenge parameter order and distinctive fixed
opaque marker occur together in the client. This identifies a software
component lineage. Other manufacturers can ship the same component.

<a id="public-evidence"></a>
## Public evidence

The [VMG1312-B10A build tree](https://github.com/Olipro/VMG1312-B10A/tree/9ae84bc248340f0cb3fb349afffd95a9939a0f02)
identifies its firmware version as `1.00(AAJZ.14)C0`. The inspected file is
[`userspace/private/apps/tr69c/tr69c_VMG1312-B10A_save`](https://github.com/Olipro/VMG1312-B10A/blob/9ae84bc248340f0cb3fb349afffd95a9939a0f02/userspace/private/apps/tr69c/tr69c_VMG1312-B10A_save).

| Property | Value |
| --- | --- |
| Repository commit | `9ae84bc248340f0cb3fb349afffd95a9939a0f02` |
| File size | 682,572 bytes |
| SHA-256 | `dc327b502d6077638c1c2d46a71a17ba35101104f1068fe79c513e6375f02602` |
| Fixed opaque marker, file offset `0x4018c` | `5ccc09c403ebaf9f0171e9517f40e41` |
| Challenge format string, file offset `0x401ac` | See below |
| Realm string, file offset `0x40550` | `IgdAuthentication` |

The challenge format string has this parameter order (a trailing space precedes
the line ending in the binary):

```http
WWW-Authenticate: Digest realm="%s", domain="%s", nonce="%s", qop="auth", algorithm=MD5, opaque="%s"
```

The shortened RFC-example-like opaque value is a useful discriminator when
combined with the realm and response template. No claim of global uniqueness
is made for a literal that can be copied or configured. The binary is linked
at its public source; no firmware is redistributed by this repository.

The binary also references `cmsLog_init` and the CMS libraries
`libcms_msg.so`, `libcms_util.so`, `libcms_boardctl.so` and `libcms_core.so`,
consistent with its placement in the Broadcom CMS client tree.

<a id="three-build-comparison"></a>
## Three ZyXEL builds compared

Reviewed 26 December 2026. Two more public trees contain a `tr69c` build with
the same challenge format, fixed opaque marker and realm. The hashes and
offsets below were computed from local copies whose Git object IDs match the
linked files.

| Build | Public file | Size | SHA-256 | Opaque / challenge / realm offset |
| --- | --- | ---: | --- | --- |
| VMG1312-B10A | [Olipro/VMG1312-B10A](https://github.com/Olipro/VMG1312-B10A/blob/9ae84bc248340f0cb3fb349afffd95a9939a0f02/userspace/private/apps/tr69c/tr69c_VMG1312-B10A_save) | 682,572 | `dc327b502d6077638c1c2d46a71a17ba35101104f1068fe79c513e6375f02602` | `0x4018c` / `0x401ac` / `0x40550` |
| C1000Z | [pyrovski/zyxel-c1000z-firmware](https://github.com/pyrovski/zyxel-c1000z-firmware/blob/c791ef191a54965e56e46f03c1f150c2891eb6c8/userspace/private/apps/tr69c/tr69c_963268GW_save) | 597,920 | `3f1419b79cfcef79cbb67c6bb25aaa49b20c24bed37a25c985259549f48a7089` | `0x3928c` / `0x392ac` / `0x395f8` |
| C1100Z | [bwbryant1/CTL_C1100Z](https://github.com/bwbryant1/CTL_C1100Z/blob/e4accfd59826698ac1c07b8014fb3eaa55474e5c/consumer/CZW002-4.12.009.0/userspace/private/apps/tr69c/tr69c_DSL-491GNU-B1B_CTLK_save) | 679,184 | `0e07eebf88297200aa8e22cd706fc988b3522535e572c929a4ef7aa17bbf5f4f` | `0x3d1a8` / `0x3d1c8` / `0x3d558` |

These are three different files with one response template. All three devices
are ZyXEL models on a Broadcom platform, so the comparison strengthens the
component link and says nothing about other manufacturers.

Sky SR102 had been reported as a fourth carrier. The `tr69c` directory of the
[public repository](https://github.com/mattmattandmatt/sky-sr102-router/tree/b5c1ccff1cb99b48fed3e75d2a674a656a224375)
we checked contains only a 25-byte Makefile. It neither confirms nor excludes
the report.

## Atlas interpretation

The [13 October Shodan record](data/mapdata/snapshot-20261013-160503/igdauthentication.json)
contains 1,540,730 matches for `"IgdAuthentication"`. Its count and collection
time remain unchanged by this attribution update. Port 30005 and 49501 slices
remain overlapping research queries; neither identifies a hardware model.

The DSLForum CPE Management response has a different challenge template.
Its [separate fingerprint note](FINGERPRINTS.md#dslforum-cpe-management) retains
an unresolved supplier. A shared RFC example alone is insufficient evidence
of a common SDK. This dossier records fingerprint evidence only.
