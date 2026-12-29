"""Offline build regression checks. Never runs the Shodan collector."""
import copy
import csv
from html import unescape
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('build_map', ROOT/'tools/build-map.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
SNAPSHOT = ROOT/'data/mapdata/snapshot-20261008-2227'


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        target = self.root/SNAPSHOT.name
        shutil.copytree(SNAPSHOT, target)
        return target

    def test_reproducible_from_unrelated_working_directory(self):
        subprocess.run(['python3', str(ROOT/'tools/build-map.py'), '--output-dir', str(self.root)],
                       cwd=self.root, check=True, capture_output=True)
        generated = ['index.html', 'atlas/tr-atlas.html', 'sitemap.xml']
        generated += [str(path.relative_to(ROOT)) for path in sorted((ROOT/'atlas/data').glob('*'))]
        generated += [str(path.relative_to(ROOT)) for path in sorted((ROOT/'publications').glob('news-*.html'))]
        for name in generated:
            self.assertEqual((self.root/name).read_bytes(), (ROOT/name).read_bytes(), name)
        for folder, pattern in (('atlas/data', '*'), ('publications', '*.html')):
            self.assertEqual({p.name for p in (self.root/folder).glob(pattern)}, {p.name for p in (ROOT/folder).glob(pattern)})
        self.assertEqual((self.root/'WANTED.md').read_bytes(), (ROOT/'WANTED.md').read_bytes())
        self.assertEqual((self.root/'ATTRIBUTIONS.md').read_bytes(), (ROOT/'ATTRIBUTIONS.md').read_bytes())
        self.assertEqual((self.root/'SPECIMENS.md').read_bytes(), (ROOT/'SPECIMENS.md').read_bytes())

    def test_data_files_split_without_loss_or_partial_items(self):
        import site_pages
        data = {'a': 1, 'big': {str(n): 'x'*40 for n in range(20)}, 'b': [1, 2]}
        parts = site_pages.data_parts(data, limit=200)
        joined = {}
        for part in parts:
            self.assertLessEqual(len(site_pages.js_json(part).encode()), 220)
            for key, value in part.items():
                joined[key] = {**joined[key], **value} if key in joined else value
        self.assertEqual(json.dumps(joined), json.dumps(data))
        for invalid in ({'list': ['x'*300]}, {'big': {'one': 'x'*300}}):
            with self.assertRaisesRegex(ValueError, 'too large'):
                site_pages.data_parts(invalid, limit=200)

    def test_public_pages_are_described_linked_and_listed(self):
        from publications import BASE, LANGS, news_file, news_pages
        sitemap = (ROOT/'sitemap.xml').read_text(encoding='utf-8')
        listed = set(re.findall('<loc>([^<]+)</loc>', sitemap))
        files = {BASE+'publications/'+path.name for path in (ROOT/'publications').glob('*.html')}
        self.assertEqual(listed, files | {BASE})
        titles, descriptions = {}, {}
        for path in sorted((ROOT/'publications').glob('*.html')):
            text = path.read_text(encoding='utf-8')
            url = BASE+'publications/'+path.name
            self.assertIn(f'<link rel="canonical" href="{url}">', text)
            title = re.search('<title>(.*?)</title>', text)[1]
            description = re.search('<meta name="description" content="([^"]*)">', text)[1]
            self.assertGreaterEqual(len(description), 40, path.name)
            self.assertLessEqual(len(unescape(description)), 160, path.name)
            self.assertNotIn(title, titles, path.name)
            self.assertNotIn(description, descriptions, path.name)
            titles[title] = descriptions[description] = path.name
            for target in re.findall('hreflang="[^"]+" href="([^"]+)"', text):
                self.assertIn(target, files)
                self.assertIn(f'hreflang="{re.search("<html lang=.(..).", text)[1]}" href="{url}"',
                              (ROOT/'publications'/target.rsplit('/', 1)[1]).read_text(encoding='utf-8'))
            for block in re.findall('<script type="application/ld\\+json">(.*?)</script>', text):
                self.assertEqual(json.loads(block)['mainEntityOfPage'], url)
        news = builder.read_news()
        own = news_pages(news)
        self.assertTrue(own)
        for lang in LANGS:
            feed = (ROOT/f'publications/news-{lang}.html').read_text(encoding='utf-8')
            for item in news:
                self.assertIn(f'<article id="{item["id"]}">', feed)
                self.assertEqual(f'href="{news_file(item["id"], lang)}"' in feed, item['id'] in own)

    def test_attribution_evidence_is_pinned_validated_and_editorial(self):
        import attribution
        with (ROOT/'registry.csv').open() as stream:
            registry = {row['id']: row for row in csv.DictReader(stream)}
        catalog = attribution.read_attributions(ROOT, registry)
        self.assertEqual((ROOT/'ATTRIBUTIONS.md').read_text(), attribution.render_attributions(catalog))
        self.assertNotIn('attributions', builder.SNAPSHOT_FIELDS)
        self.assertEqual({line for item in catalog['items'] for line in item['lines']},
                         {'tr069-client', 'digauth', 'fake-apache-openagent',
                          'igdauthentication', 'easycwmp-vanilla', 'rdk-b-ccsptr069pa',
                          'tr069-http-server', 'windtre-tr069-http-server', 'cwmpd-tr069agent',
                      'cwmp-agent-orange-tunisie', 'realtek-sdk'})
        changes = [lambda d: d['items'].append(d['items'][0]),
                   lambda d: d['items'][0]['summary'].pop('zh'),
                   lambda d: d['items'][0].update(lines=['unknown-line']),
                   lambda d: d['items'][0]['artifacts'][0].update(url='javascript:alert(1)'),
                   lambda d: d['items'][0]['artifacts'][0].update(url='https://user:secret@example.org/file'),
                   lambda d: d['items'][0]['artifacts'][0].update(sha256='bad'),
                   lambda d: d['items'][0]['artifacts'][0].pop('sha256'),
                   lambda d: d['items'][0]['artifacts'][0].update(url='https://github.com/vendor/repo/blob/main/file')]
        (self.root/'data').mkdir()
        for change in changes:
            invalid = copy.deepcopy(catalog)
            change(invalid)
            (self.root/'data/attribution-evidence.json').write_text(json.dumps(invalid))
            with self.assertRaises(ValueError):
                attribution.read_attributions(self.root, registry)

    def test_specimen_catalog_keeps_proof_and_gaps_separate(self):
        import attribution
        import specimens
        with (ROOT/'registry.csv').open() as stream:
            registry = {row['id']: row for row in csv.DictReader(stream)}
        anchors = attribution.read_attributions(ROOT, registry)
        catalog = specimens.read_specimens(ROOT, registry, anchors)
        self.assertEqual((ROOT/'SPECIMENS.md').read_text(), specimens.render_specimens(catalog))
        self.assertNotIn('specimens', builder.SNAPSHOT_FIELDS)
        records = {item['id']: item for item in catalog['items']}
        self.assertEqual(records['technicolor-tg789vac']['status'], 'negative')
        self.assertEqual(records['sky-sr102']['status'], 'pending')
        self.assertEqual(records['arcadyan-arv7519rw22']['status'], 'partial')
        self.assertTrue(records['tplink-vr1600v-v2']['artifacts'][0]['sha256'])
        (self.root/'data').mkdir()
        changes = [lambda d: d['items'].append(d['items'][0]),
                   lambda d: d['items'][0]['summary'].pop('zh'),
                   lambda d: d['items'][0].update(lines=['absent']),
                   lambda d: d['items'][0].update(status='vulnerable'),
                   lambda d: d['items'][0].update(status='pending', missing=[]),
                   lambda d: d['items'][0].update(artifact_refs=[]),
                   lambda d: d['items'][0]['artifact_refs'][0].update(title='unknown'),
                   lambda d: d['items'][0].update(files=[{'name':'/private/file','sha256':'a'*64}]),
                   lambda d: d['items'][0].update(files=[{'name':'../file','sha256':'a'*64}])]
        for change in changes:
            data = json.loads((ROOT/'data/research-specimens.json').read_text())
            change(data)
            (self.root/'data/research-specimens.json').write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                specimens.read_specimens(self.root, registry, anchors)

    def test_wanted_catalog_validation_and_editorial_scope(self):
        import csv
        import wanted
        with (ROOT/'registry.csv').open() as stream:
            registry = {row['id']: row for row in csv.DictReader(stream)}
        catalog = wanted.read_wanted(ROOT, registry)
        self.assertEqual((ROOT/'WANTED.md').read_text(), wanted.render_wanted(catalog))
        self.assertNotIn('wanted', builder.SNAPSHOT_FIELDS)
        for change in [lambda d: d['items'].append(d['items'][0]),
                       lambda d: d['items'][0]['needed'].pop('zh'),
                       lambda d: d['items'][0].update(line='unknown-line'),
                       lambda d: d['items'][0].update(status='attributed')]:
            data = json.loads((ROOT/'data/wanted.json').read_text())
            change(data)
            (self.root/'data').mkdir(exist_ok=True)
            (self.root/'data/wanted.json').write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                wanted.read_wanted(self.root, registry)

    def test_missing_line_rejected_without_publishing(self):
        snapshot = self.snapshot()
        (snapshot/'cpe-server-1-0.json').unlink()
        with self.assertRaisesRegex(ValueError, 'differ from manifest'):
            builder.build(snapshot, self.root/'output')
        self.assertFalse((self.root/'output/index.html').exists())

    def test_history_payloads_keep_dated_measurements_and_skip_unfinished_runs(self):
        data = builder.build(ROOT/'data/mapdata/snapshot-20261012-145337', self.root)
        ids = [entry['id'] for entry in data['history']['snapshots']]
        self.assertEqual(ids, sorted(ids, reverse=True))
        self.assertIn('20261010-102121', ids)
        self.assertNotIn('20261010-101524', ids)
        self.assertNotIn('20261008-1451', ids)  # Legacy dump without validated statuses.
        daily = data['history']['daily']
        self.assertEqual(len(daily), len({ident[:8] for ident in daily}))
        self.assertIn('20261008-2227', daily)
        self.assertIn('20261010-102121', daily)
        for duplicate in ('20261008-1651', '20261010-083331', '20261010-083807'):
            self.assertNotIn(duplicate, daily)
            self.assertIn(duplicate, ids)  # Exact old links remain available.
        for ident in ids:
            archive = builder.read(self.root/'atlas/snapshots'/f'{ident}.json')
            source = ROOT/'data/mapdata'/f'snapshot-{ident}'
            self.assertEqual(set(archive), set(builder.SNAPSHOT_FIELDS))
            self.assertEqual(archive['snapshot'], ident)
            self.assertEqual(archive['denominators']['park'], builder.read(source/'denominator-park.json'))
            for slug, line in archive['lines'].items():
                self.assertEqual(line['total'], builder.read(source/f'{slug}.json')['total'])
            for key, cell in archive['orgdrill'].items():
                self.assertEqual(cell, builder.read(source/'org-drill'/f'{key}.json'))
        old = builder.read(self.root/'atlas/snapshots/20261010-102121.json')
        self.assertNotIn('freeacs', old['lines'])
        self.assertIn('freeacs', data['history']['lines'])

    def test_daily_choice_keeps_full_sweep_over_later_limited_run(self):
        full = dict(collection={'scope': 'all'}, lines={'one': {}},
                    orgdrill={'one--GB': {}}, variants={})
        limited = dict(collection={'scope': 'selected'}, lines={'one': {}, 'two': {}},
                       orgdrill={}, variants={})
        self.assertEqual(builder.daily_snapshots({
            '20261013-120000': full, '20261013-180000': limited,
            '20261012-120000': full, '20261012-130000': full,
        }), ['20261013-120000', '20261012-130000'])

    def test_failed_manifest_rejected(self):
        snapshot = self.snapshot()
        manifest = builder.read(snapshot/'manifest.json')
        manifest['errors'] = ['API timeout']
        (snapshot/'manifest.json').write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'incomplete snapshot'):
            builder.build(snapshot, self.root/'output')

    def test_current_fact_commentary_preserves_snapshot_measurements_and_query_scope(self):
        old = dict(label='Observation', dork='exact query', count=12,
                   taken='2026-10-08T12:00:00Z', note='Old attribution',
                   sources=[{'file': 'METHOD.md'}],
                   collection_ref={'kind': 'variant', 'id': 'old-query'},
                   collection_source={'snapshot': 'old-snapshot'})
        other_query = dict(old, dork='different query')
        other_label = dict(old, label='Different observation')
        facts = {'line': [copy.deepcopy(old), other_query.copy(), other_label.copy()],
                 'other-line': [copy.deepcopy(old)]}
        current = {'line': [dict(old, count=999, taken='2026-10-13T12:00:00Z',
                                collection_ref={'kind': 'base', 'id': 'new-query'},
                                note='Works Systems', sources=[{'file': 'DEANON-TR069CLIENT.md'}])],
                   'new-line': [dict(old)]}
        builder.refresh_fact_commentary(facts, current)
        self.assertEqual(facts['line'][0], dict(old, note='Works Systems',
                                              sources=[{'file': 'DEANON-TR069CLIENT.md'}]))
        self.assertEqual(facts['line'][1:], [other_query, other_label])
        self.assertEqual(facts['other-line'], [old])
        self.assertNotIn('new-line', facts)

    def test_unknown_fact_line_rejected_without_publishing(self):
        snapshot = self.snapshot()
        original_read = builder.read
        def read_with_typo(path):
            value = original_read(path)
            if path == ROOT/'data/mapdata/facts.json':
                value['cwmp-server-new'] = [{'label': 'Orphaned observation'}]
            return value
        with patch.object(builder, 'read', side_effect=read_with_typo):
            with self.assertRaisesRegex(ValueError, 'Unknown fact line IDs.*cwmp-server-new'):
                builder.build(snapshot, self.root/'output')
        self.assertFalse((self.root/'output/index.html').exists())

    def test_failed_denominator_rejected(self):
        snapshot = self.snapshot()
        record = builder.read(snapshot/'denominator-http.json')
        record['collection_status'] = 'error'
        (snapshot/'denominator-http.json').write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, 'Incomplete denominator'):
            builder.build(snapshot, self.root/'output')

    def test_missing_editorial_translation_rejected(self):
        data = dict(meta=builder.read(ROOT/'data/mapmeta.json'),
                    facts=builder.read(ROOT/'data/mapdata/facts.json'),
                    orgnorm=builder.read(ROOT/'data/orgnorm.json'),
                    translations=builder.read(ROOT/'data/content-i18n.json'))
        builder.validate_translations(data)
        missing = copy.deepcopy(data)
        missing['meta']['lines']['cpe-server-1-0']['findings'].append('Новая заметка без перевода')
        with self.assertRaisesRegex(ValueError, 'Missing content translations'):
            builder.validate_translations(missing)

    def test_ui_translation_keys_match(self):
        ui = builder.read(ROOT/'data/ui-i18n.json')
        for lang in ('ru', 'es', 'zh'):
            self.assertEqual(set(ui['en']), set(ui[lang]), lang)

    def test_ecosystem_rejects_broken_and_non_public_evidence(self):
        with (ROOT/'registry.csv').open() as stream:
            registry = {row['id']: row for row in csv.DictReader(stream)}
        catalog = builder.read_ecosystem(registry)
        def check_bad(change, message):
            bad = copy.deepcopy(catalog)
            change(bad)
            original_read = builder.read
            with patch.object(builder, 'read', side_effect=lambda path: bad if path.name == 'acs-relations.json' else original_read(path)):
                with self.assertRaisesRegex(ValueError, message):
                    builder.read_ecosystem(registry)
        check_bad(lambda c: c['edges'][0].update(target='missing'), 'Dangling')
        check_bad(lambda c: c['edges'][0]['summary'].pop('zh'), 'translation')
        check_bad(lambda c: c['nodes'].append(c['nodes'][0]), 'duplicate')
        check_bad(lambda c: c['nodes'][0].update(line='genieacs-admin-ui'), 'registry role')
        check_bad(lambda c: c['edges'][0].update(sources=[{'url':'https://user:secret@example.org', 'title':'bad'}]), 'URL')
        check_bad(lambda c: c['edges'][0].update(sources=[{'file':'private/report.md'}]), 'Non-public')
        check_bad(lambda c: c['edges'][0].update(sources=[{'file':'../report.md'}]), 'Non-public')
        check_bad(lambda c: c['edges'][0].update(sources=[]), 'Missing ecosystem sources')
        check_bad(lambda c: c['edges'][0].update(map={'line':'gateway-realm','country':'IT'}), 'map scope')
        check_bad(lambda c: c['edges'][0].update(credentials='secret'), 'Unknown ecosystem edge fields')

    def test_operator_aliases_require_unambiguous_country_scopes(self):
        catalog = builder.read_operators()
        def check_bad(change, message):
            bad = copy.deepcopy(catalog)
            change(bad)
            with patch.object(builder, 'read', return_value=bad):
                with self.assertRaisesRegex(ValueError, message):
                    builder.read_operators()
        check_bad(lambda c: c['operators'][0]['aliases'].append(' TPG INTERNET PTY LTD '), 'Ambiguous')
        check_bad(lambda c: c['operators'][0].update(group='absent'), 'Unknown operator group')
        check_bad(lambda c: c['groups'][0]['source'].update(url='https://user:secret@example.org'), 'source')
        check_bad(lambda c: c['operators'].append(c['operators'][0]), 'duplicate')
        other = copy.deepcopy(catalog['operators'][0])
        other.update(id='other-country', country='GB')
        catalog['operators'].append(other)
        with patch.object(builder, 'read', return_value=catalog):
            self.assertEqual(builder.read_operators(), catalog)

    def test_ecosystem_sources_are_checked_and_old_snapshots_keep_evidence_dates(self):
        data = builder.build(SNAPSHOT, self.root/'output')
        self.assertEqual(data['ecosystem'], builder.read(ROOT/'data/acs-relations.json'))
        edge = next(e for e in data['ecosystem']['edges'] if e['id']=='mifibra-zte-deployment')
        self.assertEqual(edge['observed'], '2024-12-20')
        data['ecosystem']['edges'][0]['sources'] = [{'file':'missing-public-source.md'}]
        with self.assertRaisesRegex(ValueError, 'Invalid public source reference'):
            builder.validate_sources(data)

    def test_fact_counts_are_read_from_exact_dated_records(self):
        facts={'line':[dict(dork='"line"',count=999,collection_ref=dict(kind='variant',id='slice'))]}
        rec=dict(dork='"line"',total=0,taken='2026-10-10T10:00:00+00:00',collection_status='ok')
        fresh=builder.collected_facts(facts,self.root,lambda path:rec)
        self.assertEqual(fresh['line'][0]['count'],0)
        self.assertEqual(fresh['line'][0]['taken'],rec['taken'])
        self.assertEqual(fresh['line'][0]['historical_count'],999)
        wrong=builder.collected_facts(facts,self.root,lambda path:dict(rec,dork='different'))
        self.assertIsNone(wrong['line'][0]['count'])
        missing=builder.collected_facts(facts,self.root,lambda path:None)
        self.assertIsNone(missing['line'][0]['count'])
        self.assertEqual(facts['line'][0]['count'],999)

    def test_history_does_not_promote_partial_or_failed_snapshots(self):
        for ident,status,errors in [('20261008-000000','complete',0),('20261009-000000','complete',1),('20261010-000000','running',0)]:
            path=self.root/f'snapshot-{ident}'
            path.mkdir()
            (path/'manifest.json').write_text(json.dumps(dict(status=status,errors=errors,lines=[])))
        history=builder.snapshot_history(self.root)
        self.assertEqual(history['latest_complete'],'snapshot-20261008-000000')
        self.assertEqual(len(history['snapshots']),3)

    def test_paused_collection_cannot_publish(self):
        snapshot = self.snapshot()
        manifest = builder.read(snapshot/'manifest.json')
        manifest['status'] = 'paused'
        (snapshot/'manifest.json').write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'incomplete snapshot checkpoint'):
            builder.build(snapshot, self.root/'output')
        self.assertFalse((self.root/'output/index.html').exists())

    def test_news_requires_translations_and_evidence(self):
        news = builder.read_news()
        missing = copy.deepcopy(news)
        del missing[0]['body']['zh']
        with patch.object(builder, 'read', return_value=missing):
            with self.assertRaisesRegex(ValueError, 'Missing news translation'):
                builder.read_news()
        missing = copy.deepcopy(news)
        missing[0]['evidence'] = []
        with patch.object(builder, 'read', return_value=missing):
            with self.assertRaisesRegex(ValueError, 'Missing news evidence'):
                builder.read_news()

    def test_missing_or_escaping_source_reference_rejected(self):
        data = dict(meta={'lines':{}},facts={},variants={},news=[])
        for name in ('missing-research.md', '../outside.md', '/etc/passwd'):
            data['meta']['lines']={'line':{'sources':[{'file':name}]}}
            with self.assertRaisesRegex(ValueError,'Invalid public source'):
                builder.validate_sources(data)
        data['meta']['lines']={'line':{'sources':[{'file':'README.md','anchor':'missing-anchor'}]}}
        with self.assertRaisesRegex(ValueError,'Missing public source anchor'):
            builder.validate_sources(data)

    def test_manifesto_stays_first_when_newer_news_is_added(self):
        news = builder.read_news()
        manifesto = next(item for item in news if item['id'] == 'tron-069-manifesto')
        self.assertTrue(manifesto['pinned'])
        newer = copy.deepcopy(next(item for item in news if not item.get('pinned')
                                   and not item.get('important') and item['kind'] not in ('disclosure', 'fleet', 'investigation')))
        newer.update(id='future-news', date='2099-01-01')
        disclosure = copy.deepcopy(newer)
        disclosure.update(id='future-disclosure', kind='disclosure')
        # Reorder the input too: neither its position nor its date should pin it.
        with patch.object(builder, 'read', return_value=[newer, *reversed(news), disclosure]):
            ordered = builder.read_news()
        self.assertEqual(ordered[0]['id'], manifesto['id'])
        self.assertEqual(ordered[1]['id'], 'future-disclosure')
        first_ordinary = next(i for i, item in enumerate(ordered[1:], 1)
                              if not item.get('important') and item['kind'] not in ('disclosure', 'investigation'))
        self.assertEqual(ordered[first_ordinary]['id'], 'future-news')
        self.assertEqual({item['id'] for item in ordered[1:first_ordinary]},
                         {'future-disclosure'} | {item['id'] for item in news
                             if not item.get('pinned') and (item.get('important') or item['kind'] in ('disclosure', 'investigation'))})
        for important in (True, False):
            dates = [item['date'] for item in ordered[1:]
                     if (item.get('important', False) or item['kind'] in ('disclosure', 'investigation')) == important]
            self.assertEqual(dates, sorted(dates, reverse=True))

    def test_news_pin_and_external_links_are_validated(self):
        news = builder.read_news()
        for pinned, message in [('true', 'must be boolean'), (True, 'Only one')]:
            invalid = copy.deepcopy(news)
            invalid[1]['pinned'] = pinned
            with patch.object(builder, 'read', return_value=invalid):
                with self.assertRaisesRegex(ValueError, message):
                    builder.read_news()

        invalid = copy.deepcopy(news)
        invalid[1]['important'] = 'true'
        with patch.object(builder, 'read', return_value=invalid):
            with self.assertRaisesRegex(ValueError, 'important flag must be boolean'):
                builder.read_news()
        for url in ('javascript:alert(1)', '//example.com', 'https://user:secret@example.com', 'https://example.com/a b'):
            invalid = copy.deepcopy(news)
            invalid[0]['links'] = [{'label':'Example','url':url}]
            with patch.object(builder, 'read', return_value=invalid):
                with self.assertRaisesRegex(ValueError, 'Invalid news link'):
                    builder.read_news()

    def test_fleet_news_requires_primary_links_and_valid_relations(self):
        news = builder.read_news()
        fleet = [item for item in news if item['kind'] in ('fleet', 'investigation')]
        self.assertTrue(fleet, 'Expected fleet news to exercise validation')
        with (ROOT/'registry.csv').open() as stream:
            lines = {r['id'] for r in csv.DictReader(stream)}
        operators = builder.read_operators()
        builder.validate_news_relations(news, lines, operators)
        for related in ({'lines':['missing-line']}, {'operators':['missing-operator']},
                        {'countries':['Belgium']}, {'countries':['BE','BE']}, {'lines':'gsoap-park'},
                        {'unexpected':[]}):
            bad = copy.deepcopy(fleet[0])
            bad['related'] = related
            with self.subTest(related=related), self.assertRaises(ValueError):
                builder.validate_news_relations([bad], lines, operators)
        bad = copy.deepcopy(fleet[0])
        bad['links'] = []
        bad.pop('evidence', None)
        with patch.object(builder, 'read', return_value=[bad]):
            with self.assertRaisesRegex(ValueError, 'Missing news evidence'):
                builder.read_news()

    def test_all_lines_keep_huawei_and_its_overlapping_7547_slice(self):
        snapshot = self.snapshot()
        for slug, count in [('huaweihomegateway', 30), ('huaweihomegateway-cr-slice', 10)]:
            record = builder.read(snapshot / f'{slug}.json')
            record.update(total=count, countries=[dict(value='US', count=count)])
            (snapshot / f'{slug}.json').write_text(json.dumps(record))
        data = builder.build(snapshot, self.root / 'output')
        self.assertNotIn('excluded', data)
        other = sum(line['countries'].get('US', 0) for slug, line in data['lines'].items()
                    if slug not in ('huaweihomegateway', 'huaweihomegateway-cr-slice'))
        self.assertEqual(data['queryTotals']['US'], other + 30 + 10)

    def test_acs_contributes_to_all_line_totals(self):
        snapshot=self.snapshot()
        rec=builder.read(snapshot/'tr069-client.json')
        rec['name']='Telefónica cwmpWeb'
        (snapshot/'telefonica-cwmpweb.json').write_text(json.dumps(rec))
        manifest=builder.read(snapshot/'manifest.json')
        manifest['lines'].append(dict(name=rec['name'],file='telefonica-cwmpweb.json',collection_status='ok'))
        (snapshot/'manifest.json').write_text(json.dumps(manifest))
        data=builder.build(snapshot,self.root/'output')
        self.assertEqual(data['lines']['telefonica-cwmpweb']['service'],'acs')
        expected=sum(line['countries'].get('US',0) for slug,line in data['lines'].items())
        self.assertEqual(data['queryTotals']['US'],expected)

    def test_missing_planned_variant_blocks_build(self):
        snapshot=self.snapshot()
        manifest=builder.read(snapshot/'manifest.json')
        manifest['plan']=dict(id='run',queries=[dict(id='absent',query='test',facets='org:10')])
        (snapshot/'manifest.json').write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError,'planned variant'):
            builder.build(snapshot,self.root/'output')
        self.assertFalse((self.root/'output/index.html').exists())

    def test_variant_shares_require_same_run_denominator(self):
        snapshot=self.snapshot();directory=snapshot/'variants';directory.mkdir()
        base=dict(id='all',parent='avsystem-libcwmp',run_id='a',collection_status='ok',total=100)
        version=dict(id='v',parent='avsystem-libcwmp',run_id='b',collection_status='ok',total=25,denominator='all')
        for item in (base,version):(directory/(item['id']+'.json')).write_text(json.dumps(item))
        items=builder.read_variants(snapshot,{},['avsystem-libcwmp'])['avsystem-libcwmp']
        self.assertIsNone(next(i for i in items if i['id']=='v')['share'])
        version['run_id']='a';(directory/'v.json').write_text(json.dumps(version))
        items=builder.read_variants(snapshot,{},['avsystem-libcwmp'])['avsystem-libcwmp']
        self.assertEqual(next(i for i in items if i['id']=='v')['share'],0.25)


if __name__ == '__main__':
    unittest.main()
