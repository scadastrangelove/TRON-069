"""Search-readable parts of the public site: data files, static text and sitemap.

Search crawlers read only the first 2 MB of a page or script. The public page
therefore loads its data from separate files and carries its key text in HTML.
The offline copy keeps everything in one file.
"""
from hashlib import sha256
from html import escape
import json
import re
from xml.etree import ElementTree as ET

from publications import BASE, LANGS, feed_file, news_file, news_pages

PART_LIMIT = 1_800_000
DATA_MARK = '/*__DATA__*/{}'
SCRIPTS_MARK = '<!--__DATA_SCRIPTS__-->'
JSONLD_MARK = '<!--__JSON_LD__-->'
STATIC_NEWS = 12
BADGES = {'proven': 'b_proven', 'hypothesis': 'b_hyp', 'anonymous': 'b_anon', 'class': 'b_class'}


def js_json(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':'))
            .replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029'))


def data_parts(data, limit=PART_LIMIT):
    """Split data into ordered objects; an oversized dictionary spans several."""
    parts, size = [{}], 0
    for key, value in data.items():
        whole = len(js_json({key: value}).encode())
        if whole <= limit:
            if size + whole > limit:
                parts.append({})
                size = 0
            parts[-1][key] = value
            size += whole
            continue
        if not isinstance(value, dict):
            raise ValueError(f'Data field is too large for one file: {key}')
        for name, item in value.items():
            piece = len(js_json({name: item}).encode()) + len(key) + 6
            if piece > limit:
                raise ValueError(f'Data item is too large for one file: {key}/{name}')
            if size + piece > limit:
                parts.append({})
                size = 0
            parts[-1].setdefault(key, {})[name] = item
            size += piece
    return parts


def write_data_parts(data, output_root):
    folder = output_root/'atlas/data'
    folder.mkdir(parents=True, exist_ok=True)
    tags, names = [], set()
    for number, part in enumerate(data_parts(data), 1):
        text = f'(window.TRON_DATA=window.TRON_DATA||[]).push({js_json(part)});\n'
        name = f'part-{number}.js'
        (folder/name).write_text(text, encoding='utf-8')
        names.add(name)
        tags.append(f'<script src="atlas/data/{name}?v={sha256(text.encode()).hexdigest()[:12]}"></script>')
    for old in folder.glob('part-*.js'):
        if old.name not in names:
            old.unlink()
    return tags


def english(template, ui):
    block = template[template.index('const I18N = {'):]
    block = block[block.index('\nen: {'):block.index('\nru: {')]
    strings = {key: json.loads(value) for key, value in re.findall(r'\b(\w+):("(?:[^"\\\n]|\\.)*")', block)}
    return {**strings, **ui['en']}


def fill_labels(html, strings):
    """Put the English interface text in the markup the script later localizes."""
    def content(match):
        return match[1] + strings.get(match[3], match[4]) + match[5]
    html = re.sub(r'(<(\w+)\b[^>]*\sdata-i18n="(\w+)"[^>]*>)(.*?)(</\2>)', content, html, flags=re.S)
    for source, target in (('data-i18n-ph', 'placeholder'), ('data-i18n-title', 'title'), ('data-i18n-aria', 'aria-label')):
        def attribute(match, source=source, target=target):
            tag = match[0]
            value = strings.get(re.search(rf'\s{source}="(\w+)"', tag)[1])
            if value is None or not re.search(rf'\s{target}="', tag):
                return tag
            return re.sub(rf'(\s{target}=")[^"]*', lambda m: m[1] + escape(value, quote=True), tag, count=1)
        html = re.sub(rf'<\w+\b[^>]*\s{source}="\w+"[^>]*>', attribute, html)
    return html


def compact(value):
    if value is None:
        return '—'
    return f'{value:,}'


def line_rows(data, strings):
    names = {f['properties']['cc']: f['properties']['name'] for f in data['geo']['features']}
    rows = []
    for slug, line in sorted(data['lines'].items(), key=lambda item: -(item[1]['total'] or 0)):
        meta = data['meta']['lines'].get(slug, {})
        badge = meta.get('badge') or 'anonymous'
        vendor = meta.get('vendor') or '—'
        vendor = data['translations'].get(vendor, {}).get('en', vendor)
        top = sorted(line['countries'].items(), key=lambda item: -item[1])[:3]
        where = ', '.join(f'{names.get(cc, cc)} {compact(count)}' for cc, count in top)
        total = compact(line['total'])
        rows.append(f'<tr><td>{escape(line["name"])}</td>'
                    f'<td class="vendorcell"><span class="badge {escape(badge)}">{escape(strings[BADGES[badge]])}</span> {escape(vendor)}</td>'
                    f'<td class="num">{total}</td><td class="num">{total}</td><td class="vendorcell">{escape(where or "—")}</td></tr>')
    return ''.join(rows)


def news_cards(news):
    pages = news_pages(news)
    cards = []
    for item in news[:STATIC_NEWS]:
        title = escape(item['title']['en'])
        if item['id'] in pages:
            title = f'<a href="{BASE}publications/{news_file(item["id"], "en")}">{title}</a>'
        text = ''.join(f'<p>{escape(p)}</p>' for p in item['body']['en'].split('\n\n'))
        cards.append(f'<article class="news-card"><div class="news-meta"><time datetime="{item["date"]}">{item["date"]}</time></div>'
                     f'<h3>{title}</h3>{text}</article>')
    return ''.join(cards)


def dataset(data):
    park = data['denominators']['park']
    return {'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'TRON-069: a global TR-069/CWMP atlas',
            'description': 'Dated Shodan count aggregates for TR-069/CWMP signatures by country, network operator and port, '
                           f'with sources for each of the {len(data["lines"])} signature lines.',
            'url': BASE, 'isAccessibleForFree': True, 'inLanguage': list(LANGS),
            'license': 'https://www.apache.org/licenses/LICENSE-2.0',
            'dateModified': iso_day(data['snapshot']), 'keywords': ['TR-069', 'CWMP', 'CPE', 'ACS', 'Shodan'],
            'creator': {'@type': 'Organization', 'name': 'SCADA StrangeLove', 'url': 'https://github.com/scadastrangelove'},
            'variableMeasured': f'Shodan matches; port 7547 total {compact(park["total"])}'}


def iso_day(snapshot):
    return f'{snapshot[:4]}-{snapshot[4:6]}-{snapshot[6:8]}'


def put(html, opening, content):
    if html.count(opening) != 1:
        raise ValueError(f'Template needs one static slot: {opening}')
    return html.replace(opening, opening + content)


def prerender(template, data, ui):
    strings = english(template, ui)
    head, script = template.split('\n<script>\n', 1)
    head = fill_labels(head, strings)
    total = sum(line['total'] or 0 for line in data['lines'].values())
    head = put(head, 'id="overviewPark">', compact(data['denominators']['park']['total']))
    head = put(head, 'id="overviewSignatures">', compact(total))
    head = put(head, '<tbody id="linesBody">', line_rows(data, strings))
    head = put(head, '<div class="news-grid" id="newsGrid">', news_cards(data['news']))
    head = head.replace(JSONLD_MARK, f'<script type="application/ld+json">{js_json(dataset(data))}</script>')
    return head + '\n<script>\n' + script


def write_entry_points(template, data, ui, output_root):
    for mark in (DATA_MARK, SCRIPTS_MARK, JSONLD_MARK):
        if template.count(mark) != 1:
            raise ValueError(f'Template must contain exactly one {mark} placeholder')
    page = prerender(template, data, ui)
    tags = write_data_parts(data, output_root)
    public = page.replace(SCRIPTS_MARK, '\n'.join(tags)).replace(DATA_MARK, f'joinDataParts(window.TRON_DATA,{len(tags)})')
    offline = page.replace(SCRIPTS_MARK, '').replace(DATA_MARK, js_json(data))
    (output_root/'index.html').write_text(public, encoding='utf-8')
    (output_root/'atlas/tr-atlas.html').write_text(offline, encoding='utf-8')
    return len(public.encode()), len(offline.encode()), len(tags)


def write_sitemap(output_root, docs, news, snapshot):
    """Dates are given only where the build knows them."""
    latest = max(item['date'] for item in news)
    entries = [('', max(iso_day(snapshot), latest)), ('publications/index.html', None)]
    entries += [(f'publications/{slug}.html', None) for _, slug, _, _ in docs]
    entries += [(f'publications/{feed_file(lang)}', latest) for lang in LANGS]
    pages = news_pages(news)
    entries += [(f'publications/{news_file(item["id"], lang)}', item['date'])
                for item in news if item['id'] in pages for lang in LANGS]
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path, day in entries:
        url = ET.SubElement(sitemap, 'url')
        ET.SubElement(url, 'loc').text = BASE + path
        if day:
            ET.SubElement(url, 'lastmod').text = day
    ET.ElementTree(sitemap).write(output_root/'sitemap.xml', encoding='utf-8', xml_declaration=True)
