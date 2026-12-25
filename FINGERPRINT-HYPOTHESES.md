# Fingerprint hypotheses: ranked review

26 December 2026. This table collects the open attribution questions from
[TODO.md](TODO.md), [FINGERPRINTS.md](FINGERPRINTS.md), [ACS-HUNT.md](ACS-HUNT.md),
[NOTES.md](NOTES.md) and the [wanted list](WANTED.md). Each one was tested with
material that needs no new scan: saved snapshots and responses, binaries already
inspected, and public source repositories.

Rows are ordered by value to the atlas against the cost of the next check. A
match identifies a code family. It does not identify the device maker, and query
matches are not unique devices. Overlapping queries must not be added together.

Verdicts: **supported** means the stated claim holds on public evidence;
**refuted** means the evidence contradicts it; **open** means it is unresolved.

<a id="ranked-table"></a>
## Ranked table

| # | Hypothesis | What it adds | For | Against or missing | Cheapest decisive check | Verdict |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | CWMP-Agent is a shared component | Lineage edge | 400 status line and headers identical to netcwmp source | Device makers unknown | Public source comparison; done | **Supported**: [netcwmp](FINGERPRINTS.md#netcwmp-lineage) |
| 2 | cwmpd / TR069Agent is Intel UGW | Corrected attribution | None found in public | Realm, Server value and parameter order match netcwmp | Same source file; done | **Refuted**; netcwmp-derived |
| 3 | Sercomm, TIM, Arris and the decimal-nonce class share code | Three lineage edges, one class explained | Header template and Digest format in two Sercomm clients | Hardware makers of TIM and Charter devices | Binary and response comparison; done | **Supported** at [layout level](FINGERPRINTS.md#sercomm-response-layout) |
| 4 | Realtek line comes from the Realtek SDK CWMP client | Public source anchor | Realm literal and changed `qop` in SDK source | Device brands | Public source comparison; done | **Supported**: [SDK source](FINGERPRINTS.md#gsoap-digest-layout) |
| 5 | Three ZyXEL builds share the tr69c template | Stronger IgdAuthentication card | Same format, marker and realm in three files | All three are ZyXEL | Match hashes to public revisions; done | **Supported**: [comparison](DEANON-IGDAUTH.md#three-build-comparison) |
| 6 | ZTE matcher should split by generation on opaque | Possible sub-family | Status line differs between older and newer `httpd` | Same opaque text in all four builds and both HTTP versions on the wire | Template comparison; done | **Refuted** for [opaque](FINGERPRINTS.md#zte-status-line) |
| 7 | qacafe is a test tool in production | Corrected role, lineage edge | Realm text | Same layout and network as `ktcems.com` | Response comparison; done. A KT client binary would confirm shared code | **Refuted** as stated; [shared client likely](FINGERPRINTS.md#kt-shared-layout) |
| 8 | Gateway:7170 is Technicolor or ADB | Vendor for 58,313 matches | TIM uses Technicolor devices | Inspected Technicolor image lacks the realm and port; layout resembles Sercomm | One TIM Sercomm image containing `Gateway` | **Open**; [Sercomm added](FINGERPRINTS.md#sercomm-response-layout) |
| 9 | Askey supplies DSLForum CPE Management | Vendor for 135,620 matches | Askey supplies operators in the matching networks | Two RTF3505VW executables lack the realm; the public file list of [another RTF3505VW dump](https://github.com/R4to0/Askey-RTF3505VW-dump/tree/096df9a2e845def5fbc3a51c8dc089637e48e090/mtd0_dump/bin) names a `tr69c` client | Inspect that client, then one O2 or Telekom image | **Open**, weaker |
| 10 | DSLForum and ACSSimTool share an SDK | Lineage edge | Both use an RFC example value | Different parameter order and header block | Response comparison; done | **Refuted** as argued |
| 11 | cwmp server has a Taiwanese vendor | Vendor for 97,118 matches on 25 December | Cable operator concentration in an earlier sample from the second index | Taiwan accounts for 10.7% of Shodan matches across 93 countries and territories | Firmware containing the `Server` literal | **Open** ([distribution evidence](ACS-HUNT.md#cwmp-server-december)) |
| 12 | cwmp server belongs to the openagent family | Lineage edge | Similar header set and body type | Different order, date and body length | TP-Link Aginet or other ISP image | **Open**, weak lead |
| 13 | Korean 401 responses without a challenge form a new line | Possible new line | 35 of 300 records in one October sample | Sample was not random; no distinctive text | One Count query, then a labelled sample | **Open** |
| 14 | Realm `Authentication` is a Sercomm-layout carrier in the UAE | Possible sub-family | Two saved responses have the full layout | A word query is too broad | Count query for the full challenge | **Open** |
| 15 | Westell Secure belongs to the Sercomm layout | Sub-family | Counted beside the decimal-nonce class | Public template has different headers | One current response sample | **Open**; public evidence points away |
| 16 | Nonce format works as a detector | Matcher rule | Stable length and alphabet per family | Several families share a format | Use the full [layout table](FINGERPRINTS.md#challenge-layouts) | **Supported** only in combination |
| 17 | EZpacket Agent4.0 is a Works Systems branch | Lineage edge | Similar object and source names | No public binary or source found | One Agent4.0 binary | **Open** |
| 18 | Transport responses reveal obuspa | Possible new line | Its source contains the [USP markers](DEANON-OBUSPA.md) for WebSocket and CoAP | The same protocol markers may occur in other agents | Compare two USP implementations | **Open**; markers identify USP |
| 19 | Huawei port slices identify hardware models | Model slices | Ports differ by operator | One image carries many profiles and several ports | Compare images for several models | **Refuted** for a port alone |
| 20 | RDK-B Cisco strings identify Cisco hardware | Corrected reading | Strings name Cisco | They are literals in the [open RDK-B source](ATTRIBUTIONS.md#rdk-b-tcpcr) | Source check; done | **Refuted**; they identify code |
| 21 | tr069 http server is a TP-Link OEM lineage | Lineage edge | Three Archer VR builds; openagent code family | Other brands not inspected | One non-TP-Link image | **Supported** for [TP-Link](FINGERPRINTS.md#archer-vr-three-builds); other brands open |
| 22 | Sky SR102 carries tr69c | Another device family | Earlier report | Checked repository has only a Makefile | Client binary | **Open**; source does not help |
| 23 | CenturyLink lighttpd is a ZyXEL or Technicolor device class | Vendor | Operator uses both brands | Saved responses carry only a generic 404 | Firmware with the same lighttpd reply | **Open** |
| 24 | YapsieWorld, NettyServer and ACSSimTool suppliers | Vendors | Distinct responses, clear operator context | Public code search found no original source | Firmware from EOLO, WindTre or Adamo | **Open** |

## Scope of the checks

The binary search covered files already available to the project. A string that is
absent from those files may still exist in another process or build. The code
search used GitHub's public index and does not cover private or unindexed code.
The 300-record sample of 8 October 2026 was collected for matcher development and
is not random. Counts come from the 11 December 2026 snapshot unless a row says
otherwise.

No device was contacted for this review. No firmware image was downloaded.
Security findings are outside its scope.
