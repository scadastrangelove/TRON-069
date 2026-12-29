"""Static reading editions of the atlas's public disclosure documents."""
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urldefrag

BASE = 'https://scadastrangelove.github.io/TRON-069/'
REPO = 'https://github.com/scadastrangelove/TRON-069/blob/main/'
REGISTER = 'PUBLIC-DISCLOSURES.md'
DOCS = {'EASY-CWMP-ADVISORY.md': 'easycwmp-advisory', 'ACS-LANDSCAPE.md': 'bad-cpe'}
LANGS = {'en': 'News', 'ru': 'Новости', 'es': 'Noticias', 'zh': '新闻'}
LANGUAGE_NAMES = {'en': 'English', 'ru': 'Русский', 'es': 'Español', 'zh': '中文'}
FEEDS = {
    'en': ('TR-069 and CWMP security news', 'News from TRON-069: disclosures, fixes and research on TR-069/CWMP devices, '
           'auto-configuration servers and gSOAP, icwmp, EasyCwmp and GenieACS.'),
    'ru': ('Новости безопасности TR-069 и CWMP', 'Новости TRON-069: раскрытия уязвимостей, исправления и исследования устройств '
           'TR-069/CWMP, серверов ACS, gSOAP, icwmp, EasyCwmp и GenieACS.'),
    'es': ('Noticias de seguridad de TR-069 y CWMP', 'Noticias de TRON-069: divulgaciones, correcciones e investigación sobre '
           'equipos TR-069/CWMP, servidores ACS, gSOAP, icwmp, EasyCwmp y GenieACS.'),
    'zh': ('TR-069 与 CWMP 安全新闻', 'TRON-069 新闻：TR-069/CWMP 设备、ACS 服务器以及 gSOAP、icwmp、EasyCwmp、GenieACS 的漏洞披露、修复与研究。'),
}
LIBRARY = ('TR-069 public disclosures', 'Public vulnerability disclosures from TRON-069: advisories, fixes and research notes '
           'for TR-069/CWMP clients, auto-configuration servers and shared code.')


def documents(root):
    source = (root / REGISTER).read_text()
    matches = list(re.finditer(r'^<a id="([a-z0-9-]+)"></a>\n## (.+)$', source, re.M))
    if not matches or source.count('\n## ') != len(matches):
        raise ValueError('Each disclosure requires a stable section anchor')
    for i, match in enumerate(matches):
        end = matches[i+1].start() if i+1 < len(matches) else len(source)
        yield REGISTER, match[1], match[2], source[match.end():end]
    for name, slug in DOCS.items():
        heading, body = (root / name).read_text().split('\n', 1)
        yield name, slug, heading.removeprefix('# '), body


def reader_routes(docs):
    routes = {REGISTER: 'index.html'}
    for name, slug, title, body in docs:
        filename = slug + '.html'
        if name == REGISTER:
            routes[name + '#' + slug] = filename
        else:
            routes[name] = filename
        for anchor in re.findall(r'<a id="([a-z0-9-]+)"></a>', body):
            routes[name + '#' + anchor] = filename + '#' + anchor
    return routes


def summary(text, limit=160):
    """Shorten text to one search-result description, on a word boundary."""
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit-1]
    if ' ' in cut[limit//2:]:
        cut = cut[:cut.rindex(' ')]
    return cut.rstrip(' ,;:.—–-') + '…'


def feed_file(lang):
    return f'news-{lang}.html'


def news_file(ident, lang):
    return f'news-{lang}-{ident}.html'


def news_pages(news):
    """Items long enough to stand alone; shorter notes stay in the feed."""
    return {item['id'] for item in news
            if len(item['body']['en']) >= (250 if item['kind'] == 'disclosure' else 400)}


def alternates(name):
    links = [f'<link rel="alternate" hreflang="{lang}" href="{BASE}publications/{name(lang)}">' for lang in LANGS]
    return ''.join(links) + f'<link rel="alternate" hreflang="x-default" href="{BASE}publications/{name("en")}">'


def page(title, body, filename, lang='en', description='', head='', kind='website', site='TRON-069'):
    desc = escape(summary(description or title), quote=True)
    name, url = escape(title, quote=True), f'{BASE}publications/{filename}'
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | {site}</title><link rel="canonical" href="{url}">
<meta name="description" content="{desc}"><link rel="stylesheet" href="reader.css">
<meta property="og:site_name" content="TRON-069"><meta property="og:type" content="{kind}"><meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{url}">{head}</head>
<body><header><nav><a href="../index.html">TRON-069</a><a href="{feed_file(lang)}">{LANGS[lang]}</a><a href="index.html">Public disclosures</a></nav></header>
<main><h1>{escape(title)}</h1>{body}</main></body></html>
'''


def local_link(target, routes):
    path, fragment = urldefrag(target)
    return routes.get(target) or (routes.get(path) or '../' + path) + ('#' + fragment if fragment else '')


def language_nav(name, labels):
    return '<nav lang="en">' + ' · '.join(f'<a lang="{l}" href="{name(l)}">{v}</a>' for l,v in labels.items()) + '</nav>'


def news_text(item, lang, routes):
    text = ''.join('<p>'+escape(p)+'</p>' for p in item['body'][lang].split('\n\n'))
    links = []
    for link in item.get('links', []):
        url = link['url']
        if url.startswith(REPO) and url[len(REPO):] in routes:
            url = routes[url[len(REPO):]]
        links.append((url, link['label']))
    for ref in item.get('evidence', []):
        target = ref['file'] + ('#'+ref['anchor'] if ref.get('anchor') else '')
        links.append((local_link(target,routes), ref.get('title') or ref['file'].removesuffix('.md')))
    refs = ' · '.join(f'<a href="{escape(url)}">{escape(name)}</a>' for url,name in links)
    return f'{text}<p>{refs}</p>'


def news_schema(item, lang):
    url = f'{BASE}publications/{news_file(item["id"], lang)}'
    who = {'@type': 'Organization', 'name': 'SCADA StrangeLove', 'url': 'https://github.com/scadastrangelove'}
    data = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': item['title'][lang], 'datePublished': item['date'],
            'inLanguage': lang, 'mainEntityOfPage': url, 'author': who, 'publisher': who,
            'description': summary(item['body'][lang])}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>'


def build_news(out, news, routes):
    own = news_pages(news)
    written = set()
    for lang in LANGS:
        body = language_nav(feed_file, LANGS)
        for item in news:
            title, text = escape(item['title'][lang]), news_text(item, lang, routes)
            when = f'<time datetime="{item["date"]}">{item["date"]}</time>'
            if item['id'] in own:
                name = lambda l, ident=item['id']: news_file(ident, l)
                filename = name(lang)
                (out/filename).write_text(page(item['title'][lang], language_nav(name, LANGUAGE_NAMES)+when+text, filename, lang,
                                               item['body'][lang], alternates(name)+news_schema(item, lang), 'article',
                                               'TRON-069 '+LANGS[lang]), encoding='utf-8')
                written.add(filename)
                title = f'<a href="{filename}">{title}</a>'
            body += f'<article id="{item["id"]}">{when}<h2>{title}</h2>{text}</article>'
        heading, description = FEEDS[lang]
        (out/feed_file(lang)).write_text(page(heading, body, feed_file(lang), lang, description, alternates(feed_file)), encoding='utf-8')
    for old in out.glob('news-??-*.html'):
        if old.name not in written:
            old.unlink()


def build_reports(root, out, docs, routes):
    from markdown_it import MarkdownIt
    md = MarkdownIt('commonmark', {'html': False}).enable('table')
    out.mkdir(parents=True, exist_ok=True)
    listing = []
    for name, slug, title, body in docs:
        html = md.render(body)
        html = re.sub(r'<p>&lt;a id=&quot;([a-z0-9-]+)&quot;&gt;&lt;/a&gt;</p>', r'<a id="\1"></a>', html)
        def href(match):
            target = unescape(match[1])
            if target.startswith(('https:', 'http:', 'mailto:')):
                return match[0]
            key = name + target if target.startswith('#') else target
            return 'href="'+escape(local_link(key, routes))+'"'
        html = re.sub(r'href="([^"]+)"', href, html)
        html = html.replace('<table>', '<div class="table-wrap" tabindex="0"><table>').replace('</table>', '</table></div>')
        source = name + ('#'+slug if name == REGISTER else '')
        html += f'<footer><a href="{REPO}{source}">Source on GitHub</a></footer>'
        filename = slug + '.html'
        lead = [unescape(re.sub('<[^>]+>', '', p)) for p in re.findall(r'<p>(.*?)</p>', html, re.S)]
        # The first paragraph is sometimes only a publication date.
        desc = next((p for p in lead if len(p) >= 80), lead[0] if lead else title)
        (out/filename).write_text(page(title,html,filename,description=desc))
        listing.append(f'<li><a href="{filename}">{escape(title)}</a></li>')
    title, description = LIBRARY
    (out/'index.html').write_text(page(title, '<ul>'+''.join(listing)+'</ul>', 'index.html', description=description))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    docs = list(documents(root))
    build_reports(root,root/'publications',docs,reader_routes(docs))
