# Public project backlog

Reviewed 26 December 2026. This file records status, not instructions to run scans.

## Integrated

- [x] Stable registry IDs and CPE / ACS / mixed / unknown service roles.
- [x] Added cwmp server and Telefónica cwmpWeb signatures.
- [x] A 102-query public catalog, including all 48 observation queries and research follow-ups.
- [x] Huawei authentication, country and auxiliary-port slices.
- [x] TR069 Client variants and related-family overlap caveats.
- [x] AVSystem version counts with a same-run denominator.
- [x] All 2,457 observed country–line operator slices in the October 10 full run.
- [x] Fresh timestamped snapshots, frozen resume plans and history index.
- [x] Automatic source-fact synchronization after a successful fresh full run.
- [x] Four-language interface and project news with source links.
- [x] Public English research editions and a research-to-atlas coverage inventory.

- [x] Add the dated FOFA comparison without merging its counts into Shodan totals.
- [x] Rename the DSLForum response class; retain the stable line ID.
- [x] Add DSLForum country/port, Gateway alternate-port and CLI follow-up queries.
- [x] Collect the nine follow-ups in later dated runs; older snapshots correctly
  show them as uncollected.

## Open research

- [ ] Establish the vendor and service role of cwmp server with independent evidence.
  Lanet's equipment catalog suggests candidates; none is a confirmed attribution.
  December 26: the country distribution does not support the Taiwanese-vendor
  idea; see [the review](ACS-HUNT.md#cwmp-server-december).
- [ ] Resolve Gateway/TIM component attribution. Technicolor and ADB remain
  candidates; the inspected TIM image used port 51007 and lacked the observed
  realm, so the disassembly does not yet tie the 7170 Gateway slice to that
  component (see ACS-HUNT.md). Cross-engine data (October 13) splits the
  realm: the 7170 slice is a single-operator monoculture while auxiliary-port
  populations in the UK and Canada share the realm string under a different
  port ecology. Keep separate query scopes; the component relationship remains
  unproven. December 26: the 7170 response follows the layout of an inspected
  Sercomm client, with a different HTTP version. A TIM Sercomm image with the
  Gateway realm is needed ([comparison](FINGERPRINTS.md#sercomm-response-layout)).
- [x] Identify the software family of the main TR069 Client component: binary-proven as Works Systems OneAgent TR (October 13). Device OEM carriers are not derivable from the response and remain unlabeled.
- [x] Close RAC2V1K, F609/F612 and Arcadyan BRN acquisition hunts for component attribution; retain bounded results in the dossier.
- [ ] Verify the EZpacket Agent4.0 distribution link with a response template or binary; object-name similarity remains a hypothesis.
- [ ] Validate any hardware-model interpretation of Huawei operator slices.
  One inspected image carries many operator profiles and at least five port
  values, so a port indicates a profile and cannot identify a model by itself.
- [ ] Expand evaluation using a labeled holdout independent of discovery samples.
- [ ] Investigate transport-level signatures for obuspa without claiming absence.
- [x] Collect the DSLForum realm + Apache brand + 401 subset across all ports,
  faceted by country/operator/ASN/port (`dslforum-apache-401`, first collected
  1 November). The Count query does not measure Date presence.
- [ ] Analyze saved DSLForum banners for Date presence/absence, header order, Server, realm, status
  and body-capture completeness, with sample size, date and source per
  result; track multi-product concatenated banners separately as likely
  sensor markers. Public phrasing: "Apache in the banner: different
  implementations and response profiles."
- [x] Test the Askey lead for the DSLForum response class using the model
  references in [NOTES §9.44](NOTES.md#section-9.44). Record a public firmware
  source, version and binary hash; compare the exact CR realm and response
  template. A model listing or WPS component match does not close attribution.
  December 26: `httpd`, `csmd` and `tr69c` from RTF3505VW images lack the realm.
  The client belongs to the IgdAuthentication line
  ([comparison](DEANON-IGDAUTH.md#askey-rtf3505vw)).
- [ ] Find a DSLForum client in an O2 or Deutsche Telekom image.
- [ ] Obtain an IgdAuthentication client that omits `opaque`, for example from a
  Play or Telecom Argentina device
  ([split](DEANON-IGDAUTH.md#responses-without-opaque)).
- [x] Inspect the TR-069 client in the WindTre XX800v, VX830v and XB432v images.
  All three contain `tr069 http server`
  ([comparison](FINGERPRINTS.md#windtre-tplink-images)).
- [ ] Find a TP-Link image for SFR, Sky, TPG or StarHub with the same client.
- [x] Add all-port RomPager and mini_httpd lines, version/port slices and
  possible sensor-contamination context (see LEGACY-HTTP.md).
- [x] Record the Airties port-9080 CPE-management correction in ACS-HUNT.md;
  the mini_httpd port-9080 slice is collected. A port alone does not identify
  an Airties model or an ACS.
- [ ] Review newly found versions before adding them to the query catalog.

## Publication scope

- [x] Passive and active fingerprinting results may be published; new vulnerability findings stay private.
- [x] Apache 2.0 for project-owned code and documentation.
- [x] The separately restricted `probes` package is excluded.
- [x] Public tree prepared without old research Git history.

Raw host records, firmware, credentials and operational research details are not
part of the public repository. Daily collection is supported but not scheduled.

## Fingerprint follow-up

- [x] Add F670L second-image evidence and Huawei port-30005 firmware evidence to line cards, sources and four-language news.
- [x] Align the TR069 Client component-lineage badge and publish the sub-family fingerprint guide without a separate population count.
- [x] Publish the USP transport fingerprint note; distinguish protocol identification from obuspa implementation attribution.
- [ ] Test candidate vendor attributions for cwmp server against public
  firmware and source evidence. The 25 December Shodan snapshot puts Taiwan at
  10.7% of matches. The manufacturer remains unknown. A similar reply template
  in the Works Systems openagent family is a weak lead.
- [x] Publish TP-Link handler software-lineage evidence; retain only fingerprint
  attribution in the public edition. On 11 November, add the lineage to the
  card, source catalog and four-language news, with the official image hash.
- [x] Bring the ZTE handler-generation relationship and OpenACS query-quality
  correction into the cards and news.
- [x] Record exact public revisions and binary hashes for the three-build
  IgdAuthentication template comparison
  ([DEANON-IGDAUTH.md](DEANON-IGDAUTH.md#three-build-comparison)).
- [x] Decide whether the ZTE matcher should split by generation on the opaque
  value: no, all four inspected `httpd` builds contain it
  ([comparison](FINGERPRINTS.md#zte-status-line)).
- [ ] Check a WAN-exposed F670L banner (port 58000) against those templates.
- [x] Identify the code behind CWMP-Agent and cwmpd / TR069Agent: netcwmp
  ([source comparison](FINGERPRINTS.md#netcwmp-lineage)). Device makers remain open.
- [x] Compare the Sercomm, TIM and Arris realm responses with inspected Sercomm
  clients ([layout](FINGERPRINTS.md#sercomm-response-layout)).
- [ ] Obtain a response sample for `Westell Secure`; its public template differs
  from the Sercomm layout.
- [ ] Inspect a Korea Telecom client to confirm the shared `ktcems.com` / `qacafe`
  implementation and to show whether the 401 class without a challenge is a
  TR-069 listener ([class](FINGERPRINTS.md#kt-plain-401)).
- [x] Expand the passive IgdAuth sample and compare the marker format with SDK
  sources (resolved October 14: the family is the Broadcom tr69c client,
  binary-proven via a public ZyXEL device tree; the marker is a hardcoded
  constant in that client; pinned source and SHA-256 in
  [DEANON-IGDAUTH.md](DEANON-IGDAUTH.md)).
- [ ] Validate the easycwmp active classifier against reference builds, then
  measure dated response-class shares, including no-response and error
  outcomes. Derive generation estimates only for validated classes
  (see [FINGERPRINTS.md](FINGERPRINTS.md#easycwmp-source-comparison)).
- [ ] Validate USP transport markers across implementations and preserve dated query responses before adding a counted USP line.

## ACS research and atlas integration

- [x] Reject the Airties port-9080 ACS candidate: AirTies-Router / AR-141 web
  interfaces on Türk Telekom are CPE-side management services, not an ACS
  population (research correction, October 16; see
  [ACS-HUNT.md](ACS-HUNT.md#airties-port-9080-cpe-web-interface-not-acs)).
- [x] Separate relationship evidence from count observations.
- [x] Add the CPE–ACS graph with evidence filters, source cards and map links.
- [x] Add the measured country–operator–signature network, flow overview and matrix, exact aliases and corporate grouping.
- [x] Keep the network on mobile; support neighbor expansion, node pinning, pan, pinch zoom and shared neighborhoods.
- [ ] Refresh truncated organization facets in new dated snapshots; retain joint scope for future ASN/port drills.
- [x] Publish an English integration matrix and firmware-configuration summary.
- [x] Add the general Bad CPE trust-boundary model and four-language news.
- [ ] Record image hashes and redacted configuration excerpts for firmware-derived endpoints.
- [ ] Source the Askey HGU → Telefónica ACS configuration lead with a public
  URL, model/version and redacted excerpt before adding a graph edge.
- [ ] Resolve Gateway/TIM component attribution and nld-acs.com ownership independently.
- [ ] Find named operator deployments for RDK-B and GenieACS.
- [ ] Add exact public sources for the BT community-log lead.
- [ ] Extend the relationship catalog when operator, model and version evidence can be matched.

## Management infrastructure evidence gaps (November 12)

- [ ] Huawei image: publish a retrievable source, version and hash; independently verify EG8145V5.
- [ ] Deduplicate the 172 profile IDs and review country/operator aliases, including unresolved `at` and `mongolia`.
- [ ] Attribute organizations only within exact Huawei × port × country queries; review facet tails and label aliases.
- [ ] Verify certificate chains/keys against the firmware trust anchor; issuer-name equality alone is a discovery clue.
- [ ] Confirm service roles for CWMP-name candidates and classify broad provisioning matches.
- [ ] Add joint country × organization TLS slices when needed; global facets are not a country/operator join.

The previous 48/167 cross-match claims are withdrawn. See [the reviewed method](MANAGEMENT-INFRASTRUCTURE.md).
