# Research specimens

Inspected firmware, source trees, bounded negative results and reported leads.
Related atlas lines identify the research question. Partial, negative and pending
records do not assign a device to a measured fleet.

Reviewed: **2026-12-26**. 24 records.

[Browse in the atlas](https://scadastrangelove.github.io/TRON-069/#lang=en&tab=wanted)

<!-- Generated from data/research-specimens.json by tools/build-map.py. -->

| Sample | Material | Result | Verification |
| --- | --- | --- | --- |
| [TP-Link Archer VR1600v V2](#tplink-vr1600v-v2) | Firmware image | Match in sample | Artifact checked |
| [ZTE ZXHN H108N](#zte-h108n) | Firmware image | Match in sample | Published research note |
| [ZTE F670L · V1.1 / V9.0](#zte-f670l) | Firmware image | Match in sample | Published research note |
| [Huawei HG8145V5](#huawei-hg8145v5) | Firmware image | Match in sample | Published research note |
| [Huawei EG8145V5](#huawei-eg8145v5) | Firmware image | Awaiting verification | Reported lead |
| [D-Link DIR-615 · AthSDK GPL](#dir615-openagent) | Source code | Match in sample | Artifact checked |
| [ASUS asuswrt · OneAgent TR](#asus-oneagent) | Source code | Match in sample | Artifact checked |
| [Technicolor TG789vac v2 · MST](#technicolor-tg789vac) | Binary / dump | Scoped negative | Published research note |
| [ZyXEL VMG1312-B10A](#zyxel-vmg1312) | Binary / dump | Match in sample | Artifact checked |
| [ZyXEL C1000Z · CenturyLink](#zyxel-c1000z) | Binary / dump | Match in sample | Artifact checked |
| [ZyXEL C1100Z · CenturyLink](#zyxel-c1100z) | Binary / dump | Match in sample | Artifact checked |
| [Askey RTF3505VW](#askey-rtf3505vw) | Binary / dump | Match in sample | Artifact checked |
| [Sky SR102](#sky-sr102) | Binary / dump | Awaiting verification | Reported lead |
| [Nokia FastMile 5G Gateway 3.2](#nokia-fastmile-32) | Binary / dump | Match in sample | Artifact checked |
| [Arcadyan ARV7519RW22 · Orange](#arcadyan-arv7519rw22) | Firmware container | Partial extraction | Reported lead |
| [Speedport W723V](#speedport-w723v) | Firmware image | Scoped negative | Reported lead |
| [Sercomm RV6699 v4-RT](#sercomm-rv6699v4rt) | Binary / dump | Match in sample | Published research note |
| [Sercomm RV6688v2 · MTS](#sercomm-rv6688v2-mts) | Binary / dump | Match in sample | Published research note |
| [ZTE F670L · V9.0.11P1N40](#zte-f670l-p1n40-cspd) | Binary / dump | Match in sample | Published research note |
| [TP-Link Archer VR1600v V1 (AU)](#tplink-vr1600v-v1) | Firmware image | Match in sample | Artifact checked |
| [TP-Link Archer VR600v V2 (EU)](#tplink-vr600v-v2) | Firmware image | Match in sample | Artifact checked |
| [TP-Link XX800v (WindTre)](#tplink-xx800v-windtre) | Firmware image | Match in sample | Artifact checked |
| [TP-Link VX830v (WindTre)](#tplink-vx830v-windtre) | Firmware image | Match in sample | Artifact checked |
| [TP-Link XB432v (WindTre)](#tplink-xb432v-windtre) | Firmware image | Match in sample | Artifact checked |

<a id="tplink-vr1600v-v2"></a>
## TP-Link Archer VR1600v V2

The extracted cwmp contains tr069 http server and the response-header markers of the Works Systems openagent lineage. The official archive was downloaded again and the extracted binary hash matched.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`.

Version: `0.1.0 Build 260317 Rel.7757n`.

- [Archer VR1600v V2 · /usr/bin/cwmp (inside official firmware archive)](https://static.tp-link.com/upload/firmware/2026/202604/20260408/Archer_VR1600vV2_0.1.0_0.9.1_up_boot%28260317%29_2026-03-17_10.25.18.bin.zip) — SHA-256 `2aa70f71350cdc59606e3d10ef7b0ce25b85d1eedd3a4058f42ef6b45774fc28`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#tplink-works-lineage).

<a id="zte-h108n"></a>
## ZTE ZXHN H108N

The sample notes identify the build as FV251T6TR1. Both httpd and cspd contain cpe@zte.com; httpd also contains CPE-SERVER/1.0. Both extracted hashes were rechecked.

Result: **Match in sample**. Evidence: Published research note.

Related research: `cpe-server-1-0`, `zte`, `mini-web-server-1-0-zte-corp`.

Version: `ZTE_ZXHN_H108N_HV20_FV251T6TR1_20131118`.

- Extracted `bin/httpd` — SHA-256 `ed2d28b7557ce5f4ced8d4ba46574e188953d383a075dd9e373da915160bfb91`.

- Extracted `cspd` — SHA-256 `951876f5be0b174f59e3e4d223f42ec94ca0d7036eb4ed4d11cc64c4f8eaddd1`.

Still needed: public artifact source.

Research: [NOTES.md](NOTES.md#section-9.17).

<a id="zte-f670l"></a>
## ZTE F670L · V1.1 / V9.0

Two inspected generations contain cpe@zte.com and default CR port 58000. The separate search for the TR069 Client brand was negative in these artifacts. Both results can hold for the same firmware.

Result: **Match in sample**. Evidence: Published research note.

Related research: `zte`, `cpe-server-1-0`.

Version: `V1.1.20P3N4D / V9.0.11P1N36`.

- Extracted `V1.1.20P3N4D/httpd` — SHA-256 `3be6b7b52b74f6dfde40349247aa192df80eefad17a95037cf1ebfd601a5438b`.

- Extracted `V9.0.11P1N36/httpd` — SHA-256 `32c46786a1dcc545a90a828a55483eb88bb9034fe0d9b4185da8b416e6ea4109`.

Still needed: public artifact source.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#zte-status-line) · [NOTES.md](NOTES.md#section-9.31) · [NOTES.md](NOTES.md#section-9.34) · [DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md).

<a id="huawei-hg8145v5"></a>
## Huawei HG8145V5

The inspected image configures a CR listener on port 30005. This is a platform reference; the Huawei response does not identify every matching device model.

Result: **Match in sample**. Evidence: Published research note.

Related research: `huaweihomegateway`, `huaweihomegateway-cr-slice`.

Still needed: public artifact source, exact release / revision, binary hash.

Research: [DEANON-HUAWEI-CR.md](DEANON-HUAWEI-CR.md) · [NOTES.md](NOTES.md#section-9.31).

<a id="huawei-eg8145v5"></a>
## Huawei EG8145V5

Reported alongside HG8145V5. A separate EG8145V5 artifact has not been independently tied to the public fingerprint evidence.

Result: **Awaiting verification**. Evidence: Reported lead.

Related research: `huaweihomegateway`.

Still needed: public artifact source, exact release / revision, binary hash, CR-template comparison.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111).

<a id="dir615-openagent"></a>
## D-Link DIR-615 · AthSDK GPL

The GPL file carries the Works Systems 2006–2007 copyright and the connection-request response template. It anchors the earlier openagent branch.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `digauth`, `fake-apache-openagent`, `tr069-http-server`.

Version: `openagent-2.0`.

- [DIR-615 AthSDK · conn_req_server.c](https://github.com/nist/DIR-615/blob/272e8bbe56907d3d89e8409f4de1552b63055823/GPL_Source_Code/src/AthSDK/apps/openagent-2.0/src/tools/conn_req_server.c#L2) — SHA-256 `7fff1cfcb61b21424aedf9eec8bcedf02cc701532c1a2ffa447cf8e2e8cb0f7c`.

Research: [DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md#public-evidence).

<a id="asus-oneagent"></a>
## ASUS asuswrt · OneAgent TR

Copyright and build metadata name Works Systems OneAgent TR. A public prebuilt client supplies a corresponding 401 template; each artifact is pinned separately.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-client`.

- [ASUS asuswrt · tr.h](https://github.com/smx-smx/asuswrt-rt/blob/81404a37312b7707c29de12c3a38ef7e50eea3c8/apps/private/tr069/include/tr.h#L3) — SHA-256 `16cdbca47c18f6284b7922ff116dc27fbd9d70fee5505a7d82d7cb7d6a0479e4`.

- [ASUS asuswrt · Makefile.DSL_ASUSWRT](https://github.com/smx-smx/asuswrt-rt/blob/81404a37312b7707c29de12c3a38ef7e50eea3c8/apps/private/tr069/Makefile.DSL_ASUSWRT#L82) — SHA-256 `716c82e8b384c84defb2fd34de908cf00b41dd372fba6378139ef029e0c9dde6`.

- [ASUS asuswrt-merlin · prebuild/tr](https://github.com/gnuton/asuswrt-merlin.ng/blob/14166d1af5fc9a115c66f187e1618977b732682d/release/src/router/tr069/prebuild/tr) — SHA-256 `6ccb9cf73731b4eb70a264b845bce477512f468fbda329b98f58815b61b55d94`.

Research: [DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md#public-evidence).

<a id="technicolor-tg789vac"></a>
## Technicolor TG789vac v2 · MST

The inspected image used port 51007 and lacked the observed Gateway realm. It does not close attribution of the Gateway:7170 population. This is a binary review, not source-code proof.

Result: **Scoped negative**. Evidence: Published research note.

Related research: `gateway-realm`.

Version: `MST.TG789vac.v2-17.2.278`.

- Extracted `cwmpd` — SHA-256 `3b1de1853a16a2d109851c9887b559b5da065d6bfda4bbeabb6415245ec65301`.

Still needed: public artifact source.

Research: [ACS-HUNT.md](ACS-HUNT.md) · [ACS-URL-MINING.md](ACS-URL-MINING.md).

<a id="zyxel-vmg1312"></a>
## ZyXEL VMG1312-B10A

The public tr69c binary matches IgdAuthentication, the challenge parameter order and the fixed opaque marker. CMS symbols and library references identify the Broadcom component.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `igdauthentication`.

Version: `1.00(AAJZ.14)C0`.

- [ZyXEL VMG1312-B10A · tr69c](https://github.com/Olipro/VMG1312-B10A/blob/9ae84bc248340f0cb3fb349afffd95a9939a0f02/userspace/private/apps/tr69c/tr69c_VMG1312-B10A_save) — SHA-256 `dc327b502d6077638c1c2d46a71a17ba35101104f1068fe79c513e6375f02602`.

Research: [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#public-evidence).

<a id="zyxel-c1000z"></a>
## ZyXEL C1000Z · CenturyLink

The tr69c client from the public C1000Z tree has the same challenge format, opaque marker and realm as VMG1312-B10A. The tree also contains WPS Monitor.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `igdauthentication`.

- [ZyXEL C1000Z · tr69c](https://github.com/pyrovski/zyxel-c1000z-firmware/blob/c791ef191a54965e56e46f03c1f150c2891eb6c8/userspace/private/apps/tr69c/tr69c_963268GW_save) — SHA-256 `3f1419b79cfcef79cbb67c6bb25aaa49b20c24bed37a25c985259549f48a7089`.

Still needed: exact release / revision.

Research: [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#three-build-comparison) · [NOTES.md](NOTES.md#section-9.44) · [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111).

<a id="zyxel-c1100z"></a>
## ZyXEL C1100Z · CenturyLink

The tr69c client from the public C1100Z tree has the same challenge format, opaque marker and realm as VMG1312-B10A. The tree also contains WPS Monitor.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `igdauthentication`.

Version: `CZW002-4.12.009.0`.

- [ZyXEL C1100Z · tr69c](https://github.com/bwbryant1/CTL_C1100Z/blob/e4accfd59826698ac1c07b8014fb3eaa55474e5c/consumer/CZW002-4.12.009.0/userspace/private/apps/tr69c/tr69c_DSL-491GNU-B1B_CTLK_save) — SHA-256 `0e07eebf88297200aa8e22cd706fc988b3522535e572c929a4ef7aa17bbf5f4f`.

Research: [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#three-build-comparison) · [NOTES.md](NOTES.md#section-9.44) · [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111).

<a id="askey-rtf3505vw"></a>
## Askey RTF3505VW

The tr69c client from a public flash dump has the same challenge format, opaque marker and realm as the ZyXEL builds. It contains no DSLForum realm.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `igdauthentication`.

- [Askey RTF3505VW · tr69c](https://github.com/R4to0/Askey-RTF3505VW-dump/blob/096df9a2e845def5fbc3a51c8dc089637e48e090/mtd0_dump/bin/tr69c) — SHA-256 `2f904ee1b50dc6494a0140ca7f5cafa91d0f927ac6696d30919cc5d15606d9a0`.

Still needed: exact release / revision.

Research: [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#askey-rtf3505vw).

<a id="sky-sr102"></a>
## Sky SR102

Reported as another tr69c carrier. The tr69c directory in the public repository we checked holds only a short Makefile, so the report cannot be confirmed from it. A client binary is still needed.

Result: **Awaiting verification**. Evidence: Reported lead.

Related research: `igdauthentication`.

Still needed: public artifact source, exact release / revision, binary hash, CR-template comparison.

Research: [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#three-build-comparison) · [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111).

<a id="nokia-fastmile-32"></a>
## Nokia FastMile 5G Gateway 3.2

The public tr_agent matches the complete OneAgent 401 template and contains Workssys identification strings. The dump revision and file hash are pinned.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-client`.

- [Nokia FastMile 5G Gateway 3.2 · tr_agent](https://github.com/natumbri/FastMile_5G_Gateway_3.2/blob/3bb8cce2dcf74e97a292574bbfc69a811bb5e7ea/firmware/usr/bin/tr_agent) — SHA-256 `c964db3a877d8a0d58ac7531b8b1caab2faaeba81de4d9192ad6be24651880ed`.

Research: [DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md#public-evidence).

<a id="arcadyan-arv7519rw22"></a>
## Arcadyan ARV7519RW22 · Orange

The research report describes a parsed BRN container with the root filesystem still inaccessible. No CR signature match follows from the container structure.

Result: **Partial extraction**. Evidence: Reported lead.

Related research: `tr069-client`.

Still needed: public artifact source, exact release / revision, binary hash, CR-template comparison.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111) · [DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md).

<a id="speedport-w723v"></a>
## Speedport W723V

The research report says the sought fingerprint was absent in one inspected firmware. The hardware variant and exact release are not recorded here; this result cannot be extended to every W723V build.

Result: **Scoped negative**. Evidence: Reported lead.

Related research: `dt-speedport-sdk`.

Still needed: public artifact source, hardware variant, exact release / revision, binary hash.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#specimen-review-20261111).

<a id="sercomm-rv6699v4rt"></a>
## Sercomm RV6699 v4-RT

The cwmp client builds the response layout seen with the Sercomm, TIM and Arris realms. The literals Sercomm CPE Authentication and TR069 Client are absent from this file; the realm comes from configuration.

Result: **Match in sample**. Evidence: Published research note.

Related research: `sercomm-cpe-authentication`, `ti-cpe-authentication`, `arris-cpe-authentication`, `gateway-realm`, `tr069-client`.

- Extracted `usr/bin/cwmp` — SHA-256 `1571cb63f796969bbcd3fd954eefff64f1a0dd5359d44a75eb3bf0be816eb175`.

Still needed: public artifact source, exact release / revision.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#sercomm-response-layout) · [FINGERPRINTS.md](FINGERPRINTS.md#sample-literal-checks-20261121).

<a id="sercomm-rv6688v2-mts"></a>
## Sercomm RV6688v2 · MTS

The 478,756-byte cwmp client contains the HTTP/1.0 header template and the Digest format used by the Sercomm, TIM and Arris responses. It does not name the maker of the TIM or Charter devices.

Result: **Match in sample**. Evidence: Published research note.

Related research: `sercomm-cpe-authentication`, `ti-cpe-authentication`, `arris-cpe-authentication`.

Version: `RV6688v2-MTS-3346`.

- Extracted `cwmp` — SHA-256 `fed4b53c3089d869f576f773b2f42253edd435a7323725e238068dc6e10fbab3`.

Still needed: public artifact source.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#sercomm-response-layout).

<a id="zte-f670l-p1n40-cspd"></a>
## ZTE F670L · V9.0.11P1N40

The httpd executable of this build contains cpe@zte.com and CPE-SERVER/1.0. Its cspd executable contains neither string; the November search covered cspd only.

Result: **Match in sample**. Evidence: Published research note.

Related research: `zte`, `cpe-server-1-0`.

Version: `V9.0.11P1N40`.

- Extracted `cspd` — SHA-256 `267912935920f3252cc77e431876b39ca29ffa2c871a773fcbdd1f18f4bc2a0d`.

- Extracted `httpd` — SHA-256 `4ebc140ecc3458fb8fc0e1ca7c8165a52e70648c37bff66125949c0ebd820398`.

Still needed: public artifact source.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#zte-status-line) · [FINGERPRINTS.md](FINGERPRINTS.md#sample-literal-checks-20261121).

<a id="tplink-vr1600v-v1"></a>
## TP-Link Archer VR1600v V1 (AU)

The official image contains all three HTTP markers in /usr/bin/cwmp. The offsets and extracted file hash are listed below.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`.

Version: `2.1.0 Build 260318`.

- [Archer VR1600v V1 (AU) · /usr/bin/cwmp](https://static.tp-link.com/upload/firmware/2026/202604/20260408/Archer_VR1600vV1_2.1.0_0.9.1_up_boot%28260318%29_2026-03-18_16.40.26.bin.zip) — SHA-256 `1daf4c9e9030c0f25eb4669a17dfd8ff6f0e61d8727aec2d15e209505fd129e3`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#archer-vr-three-builds).

<a id="tplink-vr600v-v2"></a>
## TP-Link Archer VR600v V2 (EU)

The official image contains all three HTTP markers in /usr/bin/cwmp. The offsets and extracted file hash are listed below.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`.

Version: `1.2.0 Build 220112`.

- [Archer VR600v V2 (EU) · /usr/bin/cwmp](https://static.tp-link.com/upload/firmware/2022/202201/20220113/Archer_VR600v%28EU%29_v2_220112.zip) — SHA-256 `20989d127a9bccfeea3adecfa2b939a84141d192cb248483faa550c1d4a8e107`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#archer-vr-three-builds).

<a id="tplink-xx800v-windtre"></a>
## TP-Link XX800v (WindTre)

The unpacked official image contains /bin/cwmp with the tr069 http server response template and its 15-byte body. Platform: Broadcom BCM963xx.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`, `windtre-tr069-http-server`.

Version: `1.0 WI 20231031`.

- [XX800v (WindTre) · /bin/cwmp](https://static.tp-link.com/upload/firmware/2026/202604/20260408/XX800v_1.0_WI_20231031.zip) — SHA-256 `e57edbfa3e58b7de06282e3600d1129bc8dc03681f83a008c3027219c4eb8ddd`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#windtre-tplink-images).

<a id="tplink-vx830v-windtre"></a>
## TP-Link VX830v (WindTre)

The unpacked official image contains /bin/cwmp with the tr069 http server response template and its 15-byte body. Platform: MediaTek MT7986.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`, `windtre-tr069-http-server`.

Version: `1.0 WI 20250703`.

- [VX830v (WindTre) · /bin/cwmp](https://static.tp-link.com/upload/firmware/2026/202603/20260324/VX830v_1.0_WI_20250703.zip) — SHA-256 `ff9bdd4addbbe818175315f31fcada643de3af1f3eba564bbe1d9482128093a0`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#windtre-tplink-images).

<a id="tplink-xb432v-windtre"></a>
## TP-Link XB432v (WindTre)

The unpacked official image contains /bin/cwmp with the tr069 http server response template and its 15-byte body. Platform: Airoha AN7551.

Result: **Match in sample**. Evidence: Artifact checked.

Related research: `tr069-http-server`, `windtre-tr069-http-server`.

Version: `1.0 WI 20250919`.

- [XB432v (WindTre) · /bin/cwmp](https://static.tp-link.com/upload/firmware/2026/202604/20260408/XB432v_1.0_WI_20250919.zip) — SHA-256 `fbbadfd9d001028988fdba9768671a03bd97fe5b7a10d5ee1cbf0d0dfa9569fb`.

Research: [FINGERPRINTS.md](FINGERPRINTS.md#windtre-tplink-images).
