# ACS and CPE research sweep

Public edition of the 10 October 2026 investigation. Historical sample counts
below describe that research pass. The current atlas uses separately dated Count
results. A visible service or software version is not proof of vulnerability.
Later research corrections are dated separately below.

## cwmp-server

The lowercase `Server: cwmp server` response, uppercase date and 404 status formed
a distinct previously unregistered signature. The historical count was 84,418,
with concentrations in Brazil, Ukraine, South Africa, Taiwan and Belarus. Ports
included 7547, 7548 and 8069. Its manufacturer and CPE/ACS role remain unknown.
A 404 on GET does not establish that the service expects POST.

The response pattern was consistent across 100 inspected banners. Twelve host
records did not reveal a companion web interface. A separate 25-record check
found no Ruijie markers. These are bounded negatives. Checked RDK log strings and
honeypot configurations did not establish an attribution.

Operator facets include Lanet, Hsin Yeong An Cable, VIPTURBO, Cool Ideas and A1.
An operator equipment catalog suggests candidates, including TOTOLINK, but a
catalog listing does not prove which implementation produces this response.

<a id="cwmp-server-december"></a>
### December review: distribution and header layout

Reviewed 26 December 2026. An earlier sample from the second index found a
concentration at a Taiwanese cable operator. In the 25 December Shodan snapshot,
Taiwan accounts for 10,403 of 97,118 matches (10.7%), after Brazil (28,465),
Ukraine (20,455) and South Africa (11,191). The country facet contains 93
countries and territories. Equipment manufacturer attribution remains open.

The `text/plain; charset=ISO-8859-1` body type and the `Date`, `Server`,
`Connection` and `Content-Length` headers also occur in the reply template of the
inspected TP-Link client from the Works Systems openagent family. The header
order, the uppercase date and the body length differ. This is a lead for the
next firmware check, not an attribution. The atlas keeps the line anonymous.

## telefonica-cwmpweb

The `/cwmpWeb` path and `main.acs.telefonica.net` cookie domain support attribution
to a Telefónica ACS frontend. The historical query returned 1,483 matches, mostly
in Spain, with gSOAP/2.7 and BIG-IP response markers. The atlas labels this line
ACS and includes it in the default all-lines selection; the CPE role filter
excludes it. No exploitability conclusion
or active test follows from the advertised toolkit version.

## acssimtool

The original component vendor remains unresolved. A public Python reimplementation
uses the same realm; it does not establish the original vendor, deployed code or
deployed credentials. Repeated response values in a small sample do not prove
fleet-wide invariance or successful replay. The exact sample-marker query is retained in the collection catalog. New
vulnerability findings and reproduction details are outside this release.

## nettyserver

The historical 30,415-match slice was concentrated in Italy on port 7547, with
Basic authentication and lowercase headers. WindTre association remains an
operator/platform hypothesis rather than a demonstrated manufacturer attribution.

## avsystem-libcwmp

AVSystem libcwmp is a CPE component, not an ACS server. A 100-banner sample was
mostly version 5.7.9, followed by 5.6.2 and a small 5.5.3 tail. Those percentages
are not the population distribution. The collector now counts the known version
queries and a same-run total separately; unmatched versions remain a remainder.

## obuspa

The inspected WebSocket server uses libwebsockets without a distinct application
HTTP banner. No separate atlas line was added. Lack of a useful HTTP signature
does not imply that no agents are deployed; MQTT/STOMP transport further limits
what HTTP banner searches can establish.

## Singtel, Netis and RAC2V1K

Singtel cross-service observations, three Netis retail negatives and four
RAC2V1K repository checks are summarized in
[DEANON-TR069CLIENT.md](DEANON-TR069CLIENT.md). Co-hosting does not prove one
firmware image, and a finite search does not prove global absence.

Update, 13 October: public Nokia and ASUS binaries, ASUS build metadata and
Works Systems copyrights identify the main TR069 Client component as
**Works Systems OneAgent TR**. The RAC2V1K/F609/Arcadyan acquisition hunts are
closed for component attribution. The dossier records the evidence and the
remaining EZpacket distribution hypothesis.

## gateway-realm

The scoped query on port 7170 is strongly associated with Telecom Italia/TIM.
The research log's organization facets and 200-banner ISP sample supported this
association. It must not be generalized to every service using realm Gateway.

Technicolor and ADB remain candidates. A later writeup claimed a closed
Technicolor attribution after inspecting a TG789vac image, but that image
used port 51007 and did not contain the observed Gateway realm. A similar Digest
template does not resolve those gaps. The claimed integer-overflow explanation
also confused printf field width with value length. The public atlas therefore
keeps attribution open and records the 51007 control query separately.

The binary review records `cwmpd` from `MST.TG789vac.v2-17.2.278`
(197,551 bytes). The [specimen card](SPECIMENS.md#technicolor-tg789vac)
gives the SHA-256 recorded in that review. The
[firmware index](https://hack-technicolor.readthedocs.io/en/stable/Repository/#tg789vac-v2-vant-6)
lists MST as a TG789vac v2 firmware branch. The sample's operator provenance
remains open.

Review of 26 December: Sercomm joins the candidates. The saved Gateway responses
follow the layout of an inspected Sercomm RV6699 client, including `keep-alive`
and a trailing `Content-length: 0`. The client writes HTTP/1.0 and the observed
responses announce HTTP/1.1, so the question stays open. See the
[layout comparison](FINGERPRINTS.md#sercomm-response-layout).

## Airties port 9080: CPE web interface, not ACS

Research correction, 16 October 2026. The population initially described as
"Airties Cloud" on port 9080 belongs to subscriber router web interfaces on
Türk Telekom. The reviewed responses identify `AirTies-Router`, model `AR-141`,
and `mini_httpd/1.19 19dec2003`.

This closes the ACS candidate as a role misclassification. These are CPE-side
web management interfaces; the observed markers do not establish a TR-069
connection-request listener or an ACS relationship. The earlier 2,172-endpoint
lead is not an ACS count and is not added to the atlas's TR-069 totals.

## Atlas integration

The two new lines are `cwmp-server` and `telefonica-cwmpweb`. Other results appear
as qualified findings, separate research variants and project-news entries.
See [data/research-findings.json](data/research-findings.json) for coverage.
Firmware extracts, host addresses and unpublished security details are excluded.
