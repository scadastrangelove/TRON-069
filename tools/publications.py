"""Static reading editions of the atlas's public disclosure documents."""
from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import urldefrag
from xml.etree import ElementTree as ET

BASE = 'https://scadastrangelove.github.io/TRON-069/'
REPO = 'https://github.com/scadastrangelove/TRON-069/blob/main/'
REGISTER = 'PUBLIC-DISCLOSURES.md'
DOCS = {'EASY-CWMP-ADVISORY.md': 'easycwmp-advisory', 'ACS-LANDSCAPE.md': 'bad-cpe'}
LANGS = {'en': 'News', 'ru': 'Новости', 'es': 'Noticias', 'zh': '新闻'}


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


def page(title, body, filename, lang='en', description=''):
    desc = escape(description or title, quote=True)
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | TRON-069</title><link rel="canonical" href="{BASE}publications/{filename}">
<meta name="description" content="{desc}"><link rel="stylesheet" href="reader.css"></head>
<body><header><nav><a href="../index.html">TRON-069</a><a href="news-{lang}.html">{LANGS[lang]}</a><a href="index.html">Public disclosures</a></nav></header>
<main><h1>{escape(title)}</h1>{body}</main></body></html>
'''


def local_link(target, routes):
    path, fragment = urldefrag(target)
    return routes.get(target) or (routes.get(path) or '../' + path) + ('#' + fragment if fragment else '')


def build_news(out, news, routes):
    for lang, label in LANGS.items():
        body = '<nav lang="en">' + ' · '.join(f'<a lang="{l}" href="news-{l}.html">{v}</a>' for l,v in LANGS.items()) + '</nav>'
        for item in news:
            title = escape(item['title'][lang])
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
            body += f'<article id="{item["id"]}"><time>{item["date"]}</time><h2>{title}</h2>{text}<p>{refs}</p></article>'
        filename = f'news-{lang}.html'
        (out/filename).write_text(page(label, body, filename, lang))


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
        first = re.search(r'<p>(.*?)</p>', html, re.S)
        desc = unescape(re.sub('<[^>]+>', '', first[1])).replace('\n',' ') if first else title
        (out/filename).write_text(page(title,html,filename,description=desc))
        listing.append(f'<li><a href="{filename}">{escape(title)}</a></li>')
    (out/'index.html').write_text(page('TR-069 public disclosures', '<ul>'+''.join(listing)+'</ul>', 'index.html'))
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in ['', 'publications/index.html', *['publications/'+slug+'.html' for _,slug,_,_ in docs],
                 *['publications/news-'+lang+'.html' for lang in LANGS]]:
        ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text = BASE+path
    ET.ElementTree(sitemap).write(out.parent/'sitemap.xml',encoding='utf-8',xml_declaration=True)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    docs = list(documents(root))
    build_reports(root,root/'publications',docs,reader_routes(docs))
