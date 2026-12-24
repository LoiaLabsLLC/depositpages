#!/usr/bin/env python3
# Made by Loia Labs LLC. Licence: MIT, in LICENSE.
"""Tests of build_site.py against a pretend Zenodo on this machine. No outside network."""
import contextlib, hashlib, http.server, io, json, os, sys, tempfile, threading, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build_site as B
[os.environ.pop(k, None) for k in ('GITHUB_STEP_SUMMARY', 'GITHUB_REPOSITORY', 'LINK', 'TITLE', 'SITE')]; BLOB = {}; REC = {}; ST = {'busy': 0}
PAGE = b'<!doctype html><title>x</title><script>document.title="ran"</script>'; PNG = b'\x89PNG fake'
def rec(i, title, F=(), ty='software', owner='77', desc='<p>First line.</p><script>bad()</script><h2>More</h2><p>Second &amp; last.</p>', name='Doe, Jane'):
    L = []
    for n, b in F: BLOB[f'/f/{i}/{n}'] = b; L.append({'key': n, 'size': len(b), 'checksum': 'md5:' + hashlib.md5(b).hexdigest(), 'links': {'self': f'{API}/f/{i}/{n}'}})
    REC[str(i)] = {'id': i, 'conceptrecid': str(i - 1), 'conceptdoi': f'10.5281/zenodo.{i-1}', 'doi': f'10.5281/zenodo.{i}', 'owners': [{'id': owner}], 'files': L, 'links': {}, 'metadata': {'title': title, 'description': desc, 'version': '2', 'publication_date': f'2026-12-{i % 20 + 1:02d}', 'creators': [{'name': name}], 'resource_type': {'type': ty}}}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        u = urllib.parse.urlparse(s.path); p = urllib.parse.unquote(u.path); q = urllib.parse.parse_qs(u.query)
        if ST['busy']: ST['busy'] -= 1; s.send_response(503); s.end_headers(); return
        if p in BLOB: b = BLOB[p]
        elif p == '/records':
            o = q['q'][0].split(':')[1].strip('"'); X = [r for r in REC.values() if str(r['owners'][0]['id']) == o]; n, k = int(q['size'][0]), int(q['page'][0]); b = json.dumps({'hits': {'total': len(X), 'hits': X[(k-1)*n:k*n]}}).encode()
        elif p.startswith('/records/') and p[9:] in REC: b = json.dumps(REC[p[9:]]).encode()
        else: s.send_response(404); s.end_headers(); return
        s.send_response(200); s.end_headers(); s.wfile.write(b)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); API = f'http://127.0.0.1:{srv.server_port}'
def go(c, d=None, *more):
    d = d or tempfile.mkdtemp(); json.dump(c, open(d + '/deposit.json', 'w')); open(d + '/README.md', 'w').write('top\n<!-- LIST -->\n<!-- /LIST -->\nend\n'); f = io.StringIO()
    with contextlib.redirect_stdout(f): r = B.main(['--config', d + '/deposit.json', '--out', d + '/_site', '--readme', d + '/README.md', '--api', API, '--pause', '0', '--base', 'https://jane.github.io', *more])
    return r, f.getvalue(), d
N = BAD = 0
def ck(n, ok):
    global N, BAD; N += 1; BAD += not ok; print('ok  ' if ok else 'FAIL', n)
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
for i in range(30): rec(1000 + 10 * i, f'Paper {i:02d}', [('p.pdf', b'%PDF')], 'publication')
rec(5001, 'Turn <b>this</b> & that', [('scene one.html', PAGE), ('x_preview.png', PNG), ('data.csv', b'1,2')]); rec(5011, 'Two pages', [('index.html', PAGE), ('b.html', PAGE)]); rec(9001, 'A stranger', owner='88', name='Doe, Janet')
r, o, d = go({'one_of_my_records': 'https://zenodo.org/records/5001', 'title': 'Jane'}); S = d + '/_site'; I = rd(S, 'index.html'); Z = rd(S, '5000', 'index.html')
ck('one link finds all 32 records of its owner, over two pages', r == 0 and 'records 32 with a live page 2' in o)
ck('MUST NOT LIST: a record of somebody else', 'A stranger' not in I and not os.path.exists(S + '/9000'))
ck('the .html file is served byte for byte', open(S + '/5000/scene_one.html', 'rb').read() == PAGE)
ck('a file called index.html does not overwrite the record page', open(S + '/5010/page_index.html', 'rb').read() == PAGE and 'Two pages' in rd(S, '5010', 'index.html'))
ck('a script in a description never reaches the page', 'bad()' not in Z and 'Second &amp; last.' in Z)
ck('signs in a title cannot break the page', '<b>this</b>' not in Z.replace('&lt;b&gt;', '') and 'Turn &lt;b&gt;this' in Z)
ck('the shared link carries the record picture', 'og:image" content="https://jane.github.io/5000/x_preview.png' in Z)
ck('the page names Zenodo as the one to cite, with version and checksum', 'one to cite' in Z and 'Version 2' in Z and 'md5:' in Z)
M = rd(d, 'README.md'); ck('the README list is filled and the rest is left alone', M.startswith('top\n') and M.endswith('end\n') and M.count('https://doi.org/') == 32)
r, o, _ = go({'one_of_my_records': '5001', 'leave_out': ['5010']}); ck('a record can be left out', r == 0 and 'records 31' in o)
r, o, _ = go({'records': ['1000', 'https://zenodo.org/records/9001']}); ck('a list of records works without an owner', r == 0 and 'records 2' in o)
good = BLOB['/f/5001/scene one.html']; BLOB['/f/5001/scene one.html'] = PAGE + b' '; r, o, d2 = go({'one_of_my_records': '5001'}, d); ck('MUST STOP: a file that does not match its checksum; the old site stays', r == 1 and 'checksum' in o and open(S + '/5000/scene_one.html', 'rb').read() == PAGE); BLOB['/f/5001/scene one.html'] = good
r, o, _ = go({}); ck('MUST STOP: an empty deposit.json, with the fix named', r == 1 and 'one_of_my_records' in o)
r, o, _ = go({'one_of_my_records': 'my page'}); ck('MUST STOP: a link that is not a record', r == 1 and 'not a record number' in o)
ST['busy'] = 2; r, o, _ = go({'one_of_my_records': '5001'}); ck('a busy answer is tried again', r == 0)
# the phone: nothing typed but one link
E_ = {'one_of_my_records': '', 'title': 'My records'}
r, o, d = go(E_, None, '--repo', 'jane/site'); W = rd(d, '_site', 'index.html'); ck('a fresh copy with no link shows a page that says what to press, and is not an error', r == 0 and 'Almost there' in W and 'github.com/jane/site/actions/workflows/build.yml' in W)
r, o, d = go({'one_of_my_records': '5001', 'for': 'somebody'}, None, '--repo', 'jane/site'); ck('MUST NOT SHOW: a copy made from a template shows the records of the person it came from', r == 0 and 'Almost there' in rd(d, '_site', 'index.html') and not os.path.exists(d + '/_site/5000'))
r, o, d = go({'one_of_my_records': '1000', 'for': 'somebody', 'leave_out': []}, None, '--repo', 'Jane/site', '--link', ' https://zenodo.org/records/5001?q=1 ', '--title', ' Jane  Doe '); C = json.load(open(d + '/deposit.json')); ck('a link in the box is written into deposit.json with its new owner, and builds', r == 0 and 'records 32' in o and C['title'] == 'Jane Doe' and C['for'] == 'jane' and '5001' in C['one_of_my_records'])
for bad in ('https://example.com/records/5001', 'x; rm 5001', '$(id)5001'):
    r, o, d = go(E_, None, '--repo', 'jane/site', '--link', bad); ck('MUST STOP: the box refuses ' + bad, r == 1 and json.load(open(d + '/deposit.json')) == E_)
for good_ in ('5001', '10.5281/zenodo.5001', 'https://doi.org/10.5281/zenodo.5001'):
    r, o, d = go(E_, None, '--repo', 'jane/site', '--link', good_); ck('the box takes ' + good_, r == 0 and 'records 32' in o)
ck('every page has a share button, a home-screen icon and a phone width', all('id="share"' in x and 'apple-touch-icon' in x and 'width=device-width' in x for x in (I, Z)) and open(S + '/icon.png', 'rb').read()[:4] == b'\x89PNG' and json.load(open(S + '/site.webmanifest'))['name'] == 'Jane')
import re, zipfile; Y = rd(os.path.dirname(os.path.abspath(__file__)), '..', '.github', 'workflows', 'build.yml'); U = Y[Y.index("<<'PY'") + 7:Y.index('          PY\n')]; U = '\n'.join(l[10:] for l in U.split('\n')); d = tempfile.mkdtemp()
with zipfile.ZipFile(d + '/depositpages_kit (1).zip', 'w') as z:
    for n in ('depositpages/deposit.json', 'depositpages/tools/a.py', '../out.txt', '/abs.txt', 'depositpages/.github/workflows/x.yml', 'depositpages/../../up.txt'): z.writestr(n, 'x')
with zipfile.ZipFile(d + '/mine.zip', 'w') as z: z.writestr('a', 'x')
here = os.getcwd(); os.chdir(d)
with contextlib.redirect_stdout(io.StringIO()): exec(U, {})
os.chdir(here); T = sorted(os.path.relpath(os.path.join(a, f), d) for a, _, F in os.walk(d) for f in F); ck('one uploaded zip is unpacked by the workflow and taken away; other zips are left alone', T == ['deposit.json', 'mine.zip', 'tools/a.py'])
ck('MUST NOT WRITE: a path in that zip that leaves the folder or touches the workflows', not os.path.exists(os.path.join(d, '..', 'out.txt')) and not os.path.exists(os.path.join(d, '..', 'up.txt')) and not os.path.exists(d + '/.github'))
# what a reader, a search engine and a reference manager get
import xml.dom.minidom as X; r, o, d = go({'one_of_my_records': 'https://zenodo.org/records/5001', 'title': 'Jane'}); S = d + '/_site'; I = rd(S, 'index.html'); Z = rd(S, '5000', 'index.html')
J = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', Z)[1]); ck('search engines are told the title, author, date, version and DOI', J['@type'] == 'SoftwareSourceCode' and J['author'][0]['name'] == 'Doe, Jane' and J['version'] == '2' and J['identifier'] == 'https://doi.org/10.5281/zenodo.5001' and 'citation_doi" content="10.5281/zenodo.5001' in Z)
ck('MUST NOT RUN: a title with a script in it, inside that block', '</script><script>' not in B.known({'title': 'x'}, '1', '', 'a</script><script>bad()', '', '', []).replace('</script><script type', '').split('ld+json">')[1].split('</script>')[0])
ck('a BibTeX file with this version and its DOI', 'doi = {10.5281/zenodo.5001}' in rd(S, '5000', 'cite.bib') and 'version = {2}' in rd(S, '5000', 'cite.bib') and rd(S, '5000', 'cite.bib').count('{') == rd(S, '5000', 'cite.bib').count('}'))
F_ = X.parseString(rd(S, 'feed.xml')); ck('the feed is well formed, one entry a record, newest first', len(F_.getElementsByTagName('entry')) == 32 and [e.firstChild.data for e in F_.getElementsByTagName('updated')][1:] == sorted((e.firstChild.data for e in F_.getElementsByTagName('updated')[1:]), reverse=True))
ck('a site of 32 has a search box; one of 2 has none', 'id="q"' in I and 'id="q"' not in rd(go({'records': ['1000', '9001']})[2], '_site', 'index.html'))
ck('a record with a live page has the button "Check this copy", with its checksum; one without has none', 'Check this copy' in Z and hashlib.md5(PAGE).hexdigest() in Z.split('const F=')[1][:300] and 'Check this copy' not in rd(S, '1000' if os.path.exists(S + '/1000') else '999', 'index.html'))
ck('the page kept for no signal is asked for from the network first', rd(S, 'sw.js').index('fetch(e.request)') < rd(S, 'sw.js').index('caches.match'))
# zips that open in the page
b_ = io.BytesIO(); z = zipfile.ZipFile(b_, 'w', zipfile.ZIP_DEFLATED); z.writestr('a/t.txt', 'hello' * 99); z.close(); ZP = b_.getvalue(); rec(5021, 'Only a zip', [('my kit.zip', ZP), ('p.pdf', b'%PDF')]); r, o, d = go({'records': ['5021'], 'title': 'Jane'}); S = d + '/_site'; Z = rd(S, '5020', 'index.html')
ck('a zip is served byte for byte with "Look inside", and the check button covers it', open(S + '/5020/my_kit.zip', 'rb').read() == ZP and 'data-zip="my_kit.zip" data-sum="md5:' + hashlib.md5(ZP).hexdigest() in Z and '["my kit.zip", "my_kit.zip"' in Z and 'zips that open 1' in o)
ck('every site has the page that unzips and checks the reader\'s own files', 'id="pick"' in rd(S, 'unzip', 'index.html') and 'href="unzip/"' in rd(S, 'index.html') and rd(S, 'unzip.js') == rd(os.path.dirname(os.path.abspath(__file__)), 'unzip.js'))
r, o, d = go({'records': ['5021'], 'open_zips': False}); ck('zips can be left as downloads', r == 0 and 'data-zip' not in rd(d, '_site', '5020', 'index.html') and not os.path.exists(d + '/_site/5020/my_kit.zip'))
k_ = B.ALL_ZIPS; B.ALL_ZIPS = 10; r, o, d = go({'records': ['5021']}); B.ALL_ZIPS = k_; ck('zips past the size a free site may hold stay downloads', r == 0 and 'data-zip' not in rd(d, '_site', '5020', 'index.html'))
BLOB['/f/5021/my kit.zip'] = ZP + b' '; r, o, d = go({'records': ['5021']}); ck('MUST STOP: a zip that does not match its checksum', r == 1 and 'checksum' in o and not os.path.exists(d + '/_site')); BLOB['/f/5021/my kit.zip'] = ZP
# the page that opens anybody's record: on by a setting, never by itself in a copy
r, o, d = go({'records': ['5021'], 'open_any': True, 'title': 'Jane'}); S = d + '/_site'; ck('with open_any the site has the page that opens any record, a button to it, and its place in the sitemap', r == 0 and 'id="any"' in rd(S, 'open', 'index.html') and 'href="open/"' in rd(S, 'index.html') and 'https://jane.github.io/open/' in rd(S, 'sitemap.xml'))
r, o, d = go({'records': ['5021'], 'title': 'Jane'}); S = d + '/_site'; ck('MUST NOT SHOW: that page on a site that did not ask for it', r == 0 and not os.path.exists(S + '/open') and 'href="open/"' not in rd(S, 'index.html') and '/open/' not in rd(S, 'sitemap.xml'))
r, o, d = go({'one_of_my_records': '1000', 'for': 'somebody', 'open_any': True}, None, '--repo', 'Jane/site', '--link', '5001'); ck('MUST NOT SHOW: a new copy starts without it, whatever the template had', r == 0 and json.load(open(d + '/deposit.json'))['open_any'] is False and not os.path.exists(d + '/_site/open'))
json.dump({**json.load(open(d + '/deposit.json')), 'open_any': True}, open(d + '/deposit.json', 'w')); c_ = json.load(open(d + '/deposit.json')); r, o, d = go(c_, d, '--repo', 'Jane/site', '--link', '5001'); ck('and its owner may turn it on, and a later link leaves it on', r == 0 and os.path.exists(d + '/_site/open/index.html'))
ck('every page says where to get one of its own', all('href="https://github.com/LoiaLabsLLC/depositpages"' in rd(d, '_site', *x) for x in (('index.html',), ('5000', 'index.html'), ('unzip', 'index.html'), ('open', 'index.html'))))
# the records read over for slips: planted ones are named, a clean one is not
def D(*p): return ''.join(f'<p>{x}</p>' for x in p)
A_ = 'This preprint measures how the tide turns a mill wheel, hour by hour, and shows every step of the working with a pencil.'; B_ = 'This preprint counts the lamps along a harbour wall, night after night, and compares the count with the printed list.'
rec(6001, 'Tides and mill wheels', [('tides.pdf', b'%PDF'), ('tides_source (1).zip', ZP)], 'publication', '66', D('Preprint "Tides and mill wheels".', A_, 'Files: tides.pdf and tides_source.zip. See https://example.org/a/scale.html and the note where only the phrase "not yet read by the author" was changed.')); rec(6011, 'Harbour lamps counted', [('lamps.pdf', b'%PDF')], 'publication', '66', D('Preprint "Harbour lamps counted".', B_, 'Files: lamps.pdf.'))
seen = lambda o, i: [l.split(' | ', 2)[2] for l in o.split('\n') if l.startswith(f'LOOK {i} ')]
r, o, d = go({'one_of_my_records': '6001'}); ck('two clean records: nothing worth a look, with a page address, a quoted phrase and a file the phone had numbered', r == 0 and 'worth a look 0' in o and 'LOOK' not in o)
rec(6021, 'Harbour lamps, second part', [('second.pdf', b'%PDF')], 'publication', '66', ''); r, o, d = go({'one_of_my_records': '6001'}); ck('MUST SAY SO: no description, and the build still goes through', r == 0 and seen(o, 6021) == ['no description'] and os.path.exists(d + '/_site/6020/index.html'))
rec(6021, 'Granite bridges', [('bridges.pdf', b'%PDF')], 'publication', '66', D('Preprint "Tides and mill wheels".', A_, 'Files: tides.pdf and tides_source.zip.')); r, o, d = go({'one_of_my_records': '6001'}); K = ' '.join(seen(o, 6021))
ck("MUST SAY SO: another paper's description, by its text, its title, its words and its files", r == 0 and all(w in K for w in ('is also on record 6001', 'opens with the title of record 6001', 'uses 0 of the 2 main words', 'names 2 files of record 6001 and 0 of its own')))
rec(6021, 'Harbour lamps counted', [('bridges.pdf', b'%PDF')], 'publication', '66', D('Harbour lamps, once more. The code is doi:10.5281/zenodo.[CODE DOI] and the data doi:[to be filled].', 'It holds bridges.pdf and bridges_v9.zip. Not yet weighed.')); r, o, d = go({'one_of_my_records': '6001', 'look_for': ['not yet weighed']}); K = seen(o, 6021)
ck('MUST SAY SO: two blanks, one title on two records, a file that is nowhere, and words of your own', sum('a blank or a draft note left in' in k for k in K) == 2 and 'the same title as record 6011' in K and seen(o, 6011) == ['the same title as record 6021'] and 'named, but on none of the records: bridges_v9.zip; this record holds bridges.pdf' in K and 'the words "not yet weighed"' in K)
ck('MUST NOT SHOW: any of that on the site', not any('worth a look' in rd(a, f).lower() or 'draft note left in' in rd(a, f) for a, _, F in os.walk(d + '/_site') for f in F if f.endswith('.html'))); [REC.pop(k) for k in ('6001', '6011', '6021')]
print(f'{N} tests, ' + ('ALL PASS' if not BAD else f'{BAD} FAIL')); sys.exit(1 if BAD else 0)
