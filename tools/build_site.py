#!/usr/bin/env python3
# Made by Loia Labs LLC. Licence: MIT, in LICENSE.
"""DepositPages: a website made from your Zenodo records.

    python3 tools/build_site.py            reads deposit.json, writes the site into _site/ and a list into README.md
    python3 tools/build_site.py --link L   writes the link L into deposit.json first (the box on the Run workflow button)

Zenodo offers an .html file only as a download. Here it opens. Every record gets a page with its description, files and
citation; every .html file in a record runs live; every .zip can be looked into; every checksum Zenodo lists is tested before a file is used.
Zenodo stays the record of origin: every page says so and links to it. A visitor can test that for himself: the button
"Check this copy" works out the checksum in his own browser and sets it beside the one Zenodo gives.
Standard library only; no account, no key."""
import argparse, hashlib, html, html.parser, json, os, re, shutil, struct, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request, zlib
E = lambda s: html.escape(str(s), quote=True)
HOME = 'https://github.com/LoiaLabsLLC/depositpages'
MAX_PAGE, MAX_PICTURE, MAX_ZIP, ALL_ZIPS = 25_000_000, 8_000_000, 25_000_000, 400_000_000

class Stop(Exception): pass

def get(url, raw=False, tries=4, wait=20.0):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'DepositPages/1.2'}), timeout=120) as r: return r.read() if raw else json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1: raise
        except urllib.error.URLError:
            if i == tries - 1: raise
        time.sleep(wait)

def search(api, q, pause):
    out, page = [], 1
    while True:
        h = get(f'{api}/records?' + urllib.parse.urlencode({'q': q, 'size': 25, 'page': page, 'sort': 'mostrecent'}), wait=pause * 8)['hits']
        n = h['total']['value'] if isinstance(h['total'], dict) else h['total']; out += h['hits']
        if not h['hits'] or len(out) >= n: return out
        page += 1; time.sleep(pause)

def number(x):
    m = re.search(r'(\d+)/?$', str(x).strip().split('?')[0].split('#')[0])
    if not m: raise Stop(f'{x!r} is not a record number or link')
    return m[1]
def gather(c, api, pause):
    R = []
    if c.get('one_of_my_records'):
        o = [w.get('id') if isinstance(w, dict) else w for w in get(f"{api}/records/{number(c['one_of_my_records'])}", wait=pause * 8).get('owners') or []]
        if not o: raise Stop('Zenodo does not say who owns that record; fill in "owner" or "records" instead')
        c = dict(c, owner=o[0])
    if c.get('owner'): R += search(api, f"owners:{int(c['owner'])}", pause)
    if c.get('orcid'):
        o = c['orcid'].rstrip('/').split('/')[-1]
        if not re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]', o): raise Stop(f'the ORCID {o!r} is not written as 0000-0000-0000-0000')
        R += search(api, f'creators.orcid:"{o}"', pause)
    for x in c.get('records') or []:
        r = get(f'{api}/records/{number(x)}', wait=pause * 8); v = (r.get('links') or {}).get('latest'); R.append(get(v, wait=pause * 8) if v and v.startswith(api) else r)
    if not (c.get('owner') or c.get('orcid') or c.get('records')): raise Stop('deposit.json names nobody: paste a link to one of your records after "one_of_my_records"')
    seen, out, leave = set(), [], {str(x) for x in c.get('leave_out') or []}
    for r in R:
        k = str(r.get('conceptrecid') or r['id'])
        if k in seen or k in leave or str(r['id']) in leave: continue
        seen.add(k); out.append(r)
    if not out: raise Stop('Zenodo returned no records for that owner, ORCID or list')
    return out

class Text(html.parser.HTMLParser):
    """A description as plain paragraphs. Nothing from it is ever run or styled."""
    def __init__(s): super().__init__(convert_charrefs=True); s.p = ['']; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ('script', 'style'): s.skip += 1
        elif t in ('p', 'div', 'h1', 'h2', 'h3', 'h4', 'li', 'br', 'tr'): s.p.append('')
    def handle_endtag(s, t):
        if t in ('script', 'style') and s.skip: s.skip -= 1
    def handle_data(s, d):
        if not s.skip: s.p[-1] += d
def paragraphs(h): t = Text(); t.feed(h or ''); return [' '.join(x.split()) for x in t.p if x.strip()]

def files(r):
    f = r.get('files') or []
    if isinstance(f, dict): f = f.get('entries') or []
    f = f.values() if isinstance(f, dict) else f; out = []
    for x in f:
        k = x.get('links') or {}; out.append({'name': x.get('key') or x.get('filename') or 'file', 'size': int(x.get('size') or x.get('filesize') or 0), 'sum': x.get('checksum') or '', 'url': k.get('content') or k.get('self') or k.get('download') or ''})
    return out
def fetch(f):
    b = get(urllib.parse.quote(f['url'], safe=":/?&=%#+,;@!$'()*~"), raw=True);   # names may hold spaces or accents
    a, _, want = f['sum'].partition(':')
    if a not in ('md5', 'sha256') or hashlib.new(a, b).hexdigest() != want.lower(): raise Stop(f"{f['name']}: the checksum is not the one Zenodo lists")
    return b
short = lambda t: t if len(t) <= 200 else t[:200].rsplit(' ', 1)[0].rstrip(' ,;:.(') + '…'
weight = lambda n: f'{n:,} bytes' if n < 1000 else f'{n / 1e3:.0f} kB' if n < 1e6 else f'{n / 1e6:.1f} MB'
safe = lambda n: re.sub(r'[^A-Za-z0-9._-]', '_', os.path.basename(n))

CSS = '''*{box-sizing:border-box}:root{--g:#eef1f3;--p:#fff;--i:#1d262c;--s:#51606a;--l:#12508f;--e:#b9c5cd;--b:#12508f;--t:#fff}@media(prefers-color-scheme:dark){:root{--g:#151d22;--p:#1e282f;--i:#e9eef1;--s:#a9b7c0;--l:#8fc0f5;--e:#43535e;--b:#8fc0f5;--t:#10202c}}
body{margin:0;background:var(--g);color:var(--i);font:17px/1.6 Georgia,"Times New Roman",serif}main{max-width:900px;margin:0 auto;padding:40px 16px 56px}h1{font-size:clamp(28px,5vw,42px);line-height:1.15;margin:0 0 12px}h2{font-size:23px;margin:44px 0 6px}a{color:var(--l)}a:focus-visible{outline:3px solid var(--l);outline-offset:3px}p{margin:0 0 14px;overflow-wrap:anywhere}
img{max-width:100%;height:auto;display:block;border:1px solid var(--e)}.s{color:var(--s)}.b{display:inline-block;background:var(--b);color:var(--t);padding:11px 18px;text-decoration:none;font-weight:700;margin:4px 10px 4px 0}ul{list-style:none;padding:0;margin:12px 0}li{padding:10px 0;border-top:1px solid var(--e);overflow-wrap:anywhere}.r{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:24px;padding:22px 0;border-top:1px solid var(--e)}.r h3{margin:0 0 8px;font-size:21px;line-height:1.25}@media(max-width:640px){.r{grid-template-columns:1fr}}
button.b{font:inherit;font-weight:700;border:0;cursor:pointer}.b{min-height:44px}#share,.b.q,.m{background:none;color:var(--l);box-shadow:inset 0 0 0 2px var(--l)}.m{font:inherit;font-size:16px;font-weight:700;border:0;cursor:pointer;min-height:44px;padding:8px 14px;margin:2px 6px 2px 0}.in{border-left:3px solid var(--e);padding-left:12px}.in:empty{display:none}.z li{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;justify-content:space-between}.z .n{flex:1 1 220px;min-width:0}.z li>div{flex:1 1 100%;min-width:0}.n{overflow-wrap:anywhere}#mine .n,#mine .s,#mine strong{display:block}.z .n .s{display:inline}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:60vh;overflow:auto;background:var(--p);border:1px solid var(--e);padding:12px;margin:8px 0;font:14px/1.5 ui-monospace,Menlo,Consolas,monospace}iframe{width:100%;height:75vh;border:1px solid var(--e);background:#fff}.v{position:absolute;opacity:0;width:1px;height:1px}.v:focus-visible+label{outline:3px solid var(--l);outline-offset:3px}label.b{cursor:pointer}#with{width:100%;min-height:110px;resize:vertical}.z li>div:empty{display:none}.b.q{background:none;color:var(--l);box-shadow:inset 0 0 0 2px var(--l)}#q,.f,#with,#link{font:inherit;width:100%;max-width:420px;min-height:44px;padding:6px 12px;border:2px solid var(--e);background:var(--p);color:var(--i)}#link{max-width:560px}.stage{position:fixed;inset:0;z-index:9;background:var(--g);display:flex;flex-direction:column}.bar{display:flex;gap:4px 14px;align-items:center;justify-content:space-between;padding:4px 12px;font-size:14px;line-height:1.3}.bar .w{flex:none;white-space:nowrap}.stage iframe{flex:1;height:auto;min-height:0;border:0}button:disabled{opacity:.6}[hidden]{display:none!important}li a,.r div>a:not(.b),.k a{display:inline-block;padding:9px 0;min-height:44px}
@media(max-width:640px){main{padding:24px 16px 48px}h2{margin-top:32px}.b{display:block;text-align:center;margin:8px 0;width:100%}.r{gap:14px}}'''
# one button: the phone's own share sheet, or the address copied where there is none
SHARE = '''<button class="b" id="share" hidden>Share</button><script>{const b=document.getElementById('share'),n=navigator;if(n.share||n.clipboard){b.hidden=false;b.onclick=async()=>{const u=location.href.split('#')[0];try{if(n.share)await n.share({title:document.title,url:u});else{await n.clipboard.writeText(u);b.textContent='Address copied'}}catch(e){}}}}</script>'''
# the check a visitor runs himself: MD5 worked out in the browser from the bytes that this site serves, against Zenodo's own answer
CHECK = '''<h2>Check this copy</h2><p>Zenodo is the original. This button downloads each page and each zip again from this site, works out its checksum in your browser, asks Zenodo for the one it holds, and compares them.</p><p><button class="b" id="chk">Check this copy</button></p><ul id="res" aria-live="polite"></ul><script>{
const F=@FILES@,ID='@ID@';
const say=t=>{const l=document.createElement('li');l.textContent=t;document.getElementById('res').append(l)};
document.getElementById('chk').onclick=async e=>{const B=e.target;B.disabled=true;document.getElementById('res').textContent='';let Z=null;try{const r=await(await fetch('https://zenodo.org/api/records/'+ID)).json(),q=Array.isArray(r.files)?r.files:Object.values((r.files||{}).entries||{});Z=Object.fromEntries(q.map(f=>[f.key,f.checksum]))}catch(x){}
for(const[n,u,c]of F){try{const b=new Uint8Array(await(await fetch(u,{cache:'no-store'})).arrayBuffer()),z=Z&&Z[n]||c,[k,h]=z.split(':'),m=k=='md5'?await Unzip.md5(Unzip.ofBytes(b)):await Unzip.sha(b);say(m!=h?'DIFFERENT: '+n+' here has '+k+' '+m+', and Zenodo lists '+h+'. Use the file on Zenodo.':Z&&Z[n]?'The same: '+n+', '+b.length.toLocaleString('en-US')+' bytes, '+k+' '+m+'. Zenodo gave this checksum just now.':'The same as the checksum taken from Zenodo when this site was built: '+n+', '+k+' '+m+'. Zenodo did not answer just now; compare it with the one on the record.')}catch(x){say('Could not read '+n+' from this site just now.')}}B.disabled=false}}</script>'''
# the reader's own files, unpacked and checked on the reader's own device
UNZIP = '''<p class="k"><a href="../">@HOME@</a></p><h1>Unzip or check a file</h1><p>For a phone as much as for a computer. Choose a zip to see what is in it, open a file or save it. Choose any other files to see their size and checksum. Nothing is sent anywhere: the work is done on your device. On a phone take the files from Files or Downloads and not from Photos, which may hand over a changed copy.</p>
<p><input class="v" type="file" id="pick" multiple><label class="b" for="pick">Choose files</label></p><p><label for="with">To compare: paste a link to a Zenodo record, or a list of checksums. This may be left empty.</label></p><p><textarea id="with" autocomplete="off" autocapitalize="off" spellcheck="false"></textarea></p><p id="told" aria-live="polite"></p><ul id="mine"></ul><noscript><p>This page needs JavaScript.</p></noscript><script src="../unzip.js"></script>'''
# any public record of anybody, opened by the reader's own browser; a setting, because the pages in it are other people's
OPEN = '''<p class="k"><a href="../">@HOME@</a></p><h1>Open any Zenodo record</h1><p>Zenodo hands out an .html page only as a download, and a zip as one closed file. Paste a link to any public record. Its pages run here, and its zips can be looked into, very large ones too, on a phone as on a computer. No account, nothing to install.</p>
<form id="any"><p><label for="link">A link to a record, or its DOI</label></p><p><input id="link" type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="https://zenodo.org/records/"> <button class="b" type="submit">Open</button></p></form><p id="told" aria-live="polite"></p><div id="rec"></div>
<h2>What happens</h2><p>Your browser asks Zenodo itself, and nothing passes through this site. Each file is set beside the checksum Zenodo lists for it. If it differs, it is not opened. A page runs shut in a frame: it cannot see this site or your other pages. It may still ask the network for its parts, as any web page does, so open records you trust.</p><p>When a page is open, the address in your browser leads straight to it. Share it, or put it in a paper or a message.</p>
<p>What it cannot open: drafts and closed records, zips with a password, and zips of the zip64 kind. A page that needs other files beside it, or wants to keep things in the browser, may not run.</p><noscript><p>This page needs JavaScript.</p></noscript><script src="../unzip.js"></script>'''
FIND = '''<p><label for="q">Find</label> <input id="q" type="search" autocomplete="off"></p><p class="s" id="none" hidden>Nothing here has those words.</p><script>{const q=document.getElementById('q');q.oninput=()=>{const w=q.value.toLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const e of document.querySelectorAll('.r,li')){const ok=w.every(x=>e.textContent.toLowerCase().includes(x));e.hidden=!ok;n+=ok}document.getElementById('none').hidden=n>0}}</script>'''
COPY = '''<p><button class="b q" id="cp" hidden>Copy the citation</button> <a class="b q" href="cite.bib" download>BibTeX</a></p><script>{const b=document.getElementById('cp');if(navigator.clipboard){b.hidden=false;b.onclick=async()=>{await navigator.clipboard.writeText(document.getElementById('ct').textContent);b.textContent='Copied'}}}</script>'''
WORKER = '''// keeps the last copy of each page seen, so the site opens with no signal; with a signal the newest copy is always fetched first
self.addEventListener('fetch',e=>{if(e.request.method!='GET'||new URL(e.request.url).origin!=location.origin||e.request.cache=='no-store')return;e.respondWith(fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open('pages').then(k=>k.put(e.request,c))}return r}).catch(()=>caches.match(e.request).then(r=>r||Response.error())))});
'''
ANY = ' <a class="b q" href="open/">Open any Zenodo record</a>'
def bib(m, doi, year):
    q = lambda s: re.sub(r'([&%$#_{}])', r'\\\1', ' '.join(str(s).split())); a = ' and '.join(x.get('name', '') for x in m.get('creators', [])); key = re.sub(r'\W', '', (a.split(',')[0] or 'record').lower()) + str(year) + doi.split('.')[-1]
    return f"@misc{{{key},\n  author = {{{q(a)}}},\n  title = {{{q(html.unescape(m.get('title', '')))}}},\n  year = {{{year}}},\n  publisher = {{Zenodo}},\n  version = {{{q(m.get('version') or '1')}}},\n  doi = {{{doi}}}\n}}\n"
def known(m, doi, url, title, lead, date, live):
    """What search engines and reference managers read: schema.org and the citation tags."""
    ty = (m.get('resource_type') or {}).get('type', ''); kind = {'publication': 'ScholarlyArticle', 'dataset': 'Dataset', 'software': 'SoftwareSourceCode'}.get(ty, 'CreativeWork'); W = [x.get('name', '') for x in m.get('creators', [])]
    j = {'@context': 'https://schema.org', '@type': kind, 'name': title, 'description': lead, 'identifier': 'https://doi.org/' + doi, 'sameAs': 'https://doi.org/' + doi, 'author': [{'@type': 'Person', 'name': w} for w in W], 'publisher': {'@type': 'Organization', 'name': 'Zenodo'}, 'datePublished': date, 'version': str(m.get('version') or '1')}
    if url: j['url'] = url
    t = ''.join(f'<meta name="citation_author" content="{E(w)}">' for w in W) + f'<meta name="citation_title" content="{E(title)}"><meta name="citation_doi" content="{E(doi)}"><meta name="citation_publisher" content="Zenodo">' + (f'<meta name="citation_publication_date" content="{E(date.replace("-", "/"))}">' if date else '')
    return t + '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
def icon(n=180, ink=(18, 80, 143)):
    """A home-screen icon: a white page with a play mark, drawn dot by dot, so that no picture has to be shipped."""
    rows = b''
    for y in range(n):
        rows += b'\0'
        for x in range(n):
            u, v = (x + .5) / n, (y + .5) / n; page_, play = .24 < u < .76 and .16 < v < .84, .41 < u < .63 and abs(v - .5) < .17 * (1 - (u - .41) / .22); rows += bytes(ink if play or not page_ else (255, 255, 255))
    part = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows, 9)) + part(b'IEND', b'')
def page(title, desc, body, base, path, pic=None, extra=''):
    up = '../' * path.count('/')
    og = f'<meta property="og:image" content="{E(base + pic)}"><meta name="twitter:card" content="summary_large_image">' if pic and base else ''
    can = f'<link rel="canonical" href="{E(base + path)}"><meta property="og:url" content="{E(base + path)}">' if base else ''
    return f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><link rel="icon" href="{up}icon.png"><link rel="apple-touch-icon" href="{up}icon.png"><link rel="manifest" href="{up}site.webmanifest"><meta name="theme-color" content="#12508f"><meta name="description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">{og}{can}{extra}<link rel="alternate" type="application/atom+xml" title="New versions" href="{up}feed.xml"><style>{CSS}</style></head><body><main>\n{body}\n<p class="s">Zenodo is the record of origin and the one to cite. Made with <a href="{HOME}">DepositPages</a>: free, from anybody’s records.</p></main><script>if("serviceWorker"in navigator&&location.protocol=="https:")navigator.serviceWorker.register("{up}sw.js")</script></body></html>\n'

plain = lambda t: ' '.join(re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', html.unescape(t or '')).encode('ascii', 'ignore').decode().lower()).split())
BLANK = re.compile(r'to be (?:filled|added|assigned|announced)\b|zenodo\.\[|zenodo\.[Xx]{3,}|\[[A-Za-z0-9 ]{0,30}\bDOI\]|\[(?:TBD|TODO)\]|\bTODO\b|(?<!["“])[Nn]ot yet read by the author')
COMMON = set('about against check checked checks code data every exact exactly first from note notes paper record records their three version versions what where which with without worked hand'.split())
def look_over(R, words=()):
    """What a reader may trip over in the records themselves: one line for each. It never stops a build and never goes on the site."""
    X = []
    for r in R:
        m = r['metadata']; P = paragraphs(m.get('description')); t = '\n'.join(P); own = {re.sub(r' ?\(\d+\)(?=\.)', '', f['name']) for f in files(r)}
        named = set(re.findall(r'(?<![\w/.\-])[A-Za-z0-9][\w.\-]*\.(?:pdf|zip|html|epub|docx)\b', t)); X.append({'id': str(r['id']), 'title': ' '.join(html.unescape(m.get('title') or '').split()), 'P': P, 't': t, 'own': own, 'named': named, 'paper': (m.get('resource_type') or {}).get('type') == 'publication'})
    for x in X: x['p'] = plain(x['t']); x['q'] = plain(x['title']); x['long'] = {plain(a) for a in x['P'] if len(a) > 80}
    out = []
    for x in X:
        say = lambda w: out.append((x['id'], x['title'], w)); Y = [y for y in X if y is not x]; same = [y['id'] for y in Y if y['q'] == x['q']]
        if same: say('the same title as record ' + ', '.join(same))
        if len(x['p']) < 40: say('no description'); continue
        for b in BLANK.finditer(x['t']): say('a blank or a draft note left in: "...' + ' '.join(x['t'][max(0, b.start() - 45):b.end() + 25].split()) + '..."')
        for w in words:
            if w and plain(w) in x['p']: say(f'the words "{w}"')
        n = sum(map(len, x['long']))
        for y in Y:
            k = sum(len(a) for a in x['long'] & y['long'])
            if n and k > .6 * n: say(f"{100 * k // n}% of the description is also on record {y['id']}, {y['title']}")
        W = {w for w in x['q'].split() if len(w) > 4} - COMMON; hit = [w for w in W if w[:6] in x['p']]
        if len(W) > 1 and 3 * len(hit) < len(W): say(f'the description uses {len(hit)} of the {len(W)} main words of the title')
        if x['paper'] and x['q'] not in x['p'][:900]:
            for y in Y:
                if y['paper'] and len(y['q']) > 15 and y['q'] != x['q'] and y['q'] in x['p'][:500]: say(f"the description opens with the title of record {y['id']}, {y['title']}")
        mine = x['named'] & x['own']
        for y in Y:
            k = x['named'] & y['own'] - x['own']
            if len(k) > max(1, len(mine)): say(f"the description names {len(k)} files of record {y['id']} and {len(mine)} of its own")
        lost = sorted(f for f in x['named'] - x['own'] if not any(f in y['own'] for y in Y))
        if lost: say('named, but on none of the records: ' + ', '.join(lost[:6]) + (' and more' if len(lost) > 6 else '') + '; this record holds ' + (', '.join(sorted(x['own'])[:4]) or 'no file'))
    return out

def build(c, api, out, base, pause, log=print):
    R = gather(c, api, pause); log(len(R), 'records'); c['look'] = look_over(R, c.get('look_for') or ()); tmp = out + '.new'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); L = []; room = ALL_ZIPS
    for r in R:
        m = r['metadata']; k = str(r.get('conceptrecid') or r['id']); d = os.path.join(tmp, k); os.makedirs(d); F = files(r)
        title = ' '.join(html.unescape(m.get('title') or 'Untitled').split()); P = paragraphs(m.get('description')); doi = r.get('conceptdoi') or r.get('doi') or ''; lead = short(P[0] if P else title); date = str(m.get('publication_date') or r.get('created') or '')[:10]
        who = '; '.join(x.get('name', '') for x in m.get('creators', [])); live, pic, notes, zips, served = [], None, [], {}, []
        for f in F:
            low = f['name'].lower()
            if low.endswith(('.html', '.htm')):
                if f['size'] > MAX_PAGE: notes.append(f"{f['name']} is over 25 MB and stays a download"); continue
                n = safe(f['name']); n = 'page_' + n if n.lower() == 'index.html' else n; open(os.path.join(d, n), 'wb').write(fetch(f)); live.append(n); served.append([f['name'], n, f['sum']])
            elif low.endswith('.zip') and c.get('open_zips', True) and 0 < f['size'] <= MAX_ZIP and room >= f['size'] and safe(f['name']) not in zips.values():
                n = safe(f['name']); open(os.path.join(d, n), 'wb').write(fetch(f)); zips[f['name']] = n; served.append([f['name'], n, f['sum']]); room -= f['size']
        pics = sorted((f for f in F if f['name'].lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) and 0 < f['size'] <= MAX_PICTURE), key=lambda f: ('preview' not in f['name'].lower(), f['name']))
        if pics: pic = safe(pics[0]['name']); open(os.path.join(d, pic), 'wb').write(fetch(pics[0]))
        go = ''.join(f'<a class="b" href="{E(n)}">Open {E(n) if len(live) > 1 else "the page"}</a>' for n in live)
        fl = ''.join(f'<li><a href="https://zenodo.org/records/{E(r["id"])}/files/{E(urllib.parse.quote(f["name"]))}">{E(f["name"])}</a> <span class="s">{f["size"]:,} bytes, {E(f["sum"])}</span>' + (f' <button type="button" class="m" data-zip="{E(zips[f["name"]])}" data-sum="{E(f["sum"])}">Look inside ({weight(f["size"])})</button><div class="in"></div>' if f['name'] in zips else '') + '</li>' for f in F)
        body = f'<p class="k"><a href="../">{E(c["title"])}</a></p><h1>{E(title)}</h1><p class="s">{E(who.rstrip("."))}. Version {E(m.get("version") or "1")}. <a href="https://doi.org/{E(doi)}">{E(doi)}</a></p>' + f'<p>{go}{SHARE}</p>' + (f'<img src="{E(pic)}" alt="Picture from the record {E(title)}">' if pic else '') + '<h2>About</h2>' + ''.join(f'<p>{E(x)}</p>' for x in P) + ''.join(f'<p class="s">{E(x)}</p>' for x in notes) + f'<h2>Files</h2><ul>{fl}</ul><h2>To cite</h2><p id="ct">{E(who.rstrip("."))} ({E(date[:4])}). {E(title)}. Version {E(m.get("version") or "1")}. Zenodo. https://doi.org/{E(r.get("doi") or doi)}</p>' + COPY + (CHECK.replace('@ID@', re.sub(r'\D', '', str(r['id']))).replace('@FILES@', json.dumps(served).replace('<', '\\u003c')) if served else '') + ('<script src="../unzip.js"></script>' if served else '')
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(title, lead, body, base, k + '/', f'{k}/{pic}' if pic else None, known(m, r.get('doi') or doi, base + k + '/' if base else '', title, lead, date, live))); open(os.path.join(d, 'cite.bib'), 'w', encoding='utf-8').write(bib(m, r.get('doi') or doi, date[:4]))
        ty = (m.get('resource_type') or {}).get('type', ''); L.append({'k': k, 'title': title, 'live': live, 'pic': pic, 'lead': lead, 'doi': doi, 'date': date, 'version': str(m.get('version') or '1'), 'zips': len(zips), 'group': 0 if live else 1 if ty == 'publication' else 2}); time.sleep(pause / 4)
    L.sort(key=lambda x: (x['group'], x['title'].lower())); H = ('Open live', 'Papers', 'Code, data and more'); body = f'<h1>{E(c["title"])}</h1><p>{E(c.get("intro", ""))}</p><p>{SHARE}{ANY if c.get("open_any") else ""}</p>' + (FIND if len(L) > 7 else '')
    for g, h in enumerate(H):
        X = [x for x in L if x['group'] == g]
        if not X: continue
        body += f'<h2>{h}</h2>' + (''.join(f'<div class="r"><a href="{x["k"]}/{E(x["live"][0])}">' + (f'<img src="{x["k"]}/{E(x["pic"])}" alt="Picture from {E(x["title"])}">' if x['pic'] else 'Open') + f'</a><div><h3>{E(x["title"])}</h3><p>{E(x["lead"])}</p><a class="b" href="{x["k"]}/{E(x["live"][0])}">Open the page</a><a href="{x["k"]}/">About it</a></div></div>' for x in X) if g == 0 else '<ul>' + ''.join(f'<li><a href="{x["k"]}/">{E(x["title"])}</a></li>' for x in X) + '</ul>')
    body += '<h2>On your own device</h2><p><a class="b q" href="unzip/">Unzip or check a file</a></p>'; first = next((x for x in L if x['pic']), None)
    open(os.path.join(tmp, 'index.html'), 'w', encoding='utf-8').write(page(c['title'], c.get('intro', ''), body, base, '', f"{first['k']}/{first['pic']}" if first else None)); extras(tmp, c, base); feed(tmp, c, L, base)
    if base: open(os.path.join(tmp, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{E(base + u)}</loc></url>' for u in ['', 'unzip/'] + (['open/'] if c.get('open_any') else []) + [x['k'] + '/' for x in L]) + '</urlset>\n')
    shutil.rmtree(out, ignore_errors=True); os.rename(tmp, out); return L, H

def feed(tmp, c, L, base):
    """An Atom feed: one entry a record, dated and with its version, so a reader hears of new ones."""
    S = sorted((x for x in L if x['date']), key=lambda x: x['date'], reverse=True); at = lambda d: f'{d}T00:00:00Z'
    open(os.path.join(tmp, 'feed.xml'), 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>{E(c["title"])}</title><id>{E(base or "urn:depositpages")}</id><updated>{at(S[0]["date"]) if S else "2000-01-01T00:00:00Z"}</updated>' + ''.join(f'<entry><title>{E(x["title"])}, version {E(x["version"])}</title><id>https://doi.org/{E(x["doi"])}#{E(x["version"])}</id><updated>{at(x["date"])}</updated><link href="{E(base + x["k"] + "/" if base else "https://doi.org/" + x["doi"])}"/><summary>{E(x["lead"])}</summary></entry>' for x in S) + '</feed>\n')
def extras(tmp, c, base):
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unzip.js'), os.path.join(tmp, 'unzip.js')); os.makedirs(os.path.join(tmp, 'unzip'))
    open(os.path.join(tmp, 'unzip', 'index.html'), 'w', encoding='utf-8').write(page('Unzip or check a file', 'Open a zip on a phone or a computer, save the files in it, and compare checksums. Nothing is sent anywhere.', UNZIP.replace('@HOME@', E(c['title'])), base, 'unzip/'))
    if c.get('open_any'): os.makedirs(os.path.join(tmp, 'open')); open(os.path.join(tmp, 'open', 'index.html'), 'w', encoding='utf-8').write(page('Open any Zenodo record', 'Paste a link to any public Zenodo record: its .html pages run in your browser and its zips can be looked into. No account, nothing to install.', OPEN.replace('@HOME@', E(c['title'])), base, 'open/'))
    open(os.path.join(tmp, 'sw.js'), 'w', encoding='utf-8').write(WORKER)
    open(os.path.join(tmp, '.nojekyll'), 'w').close(); open(os.path.join(tmp, 'icon.png'), 'wb').write(icon())
    json.dump({'name': c['title'], 'short_name': c['title'][:12].strip(), 'start_url': './', 'display': 'browser', 'background_color': '#eef1f3', 'theme_color': '#12508f', 'icons': [{'src': 'icon.png', 'sizes': '180x180', 'type': 'image/png'}]}, open(os.path.join(tmp, 'site.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False)
def welcome(out, base, repo):
    """The first page of a fresh copy: nothing to show yet, and the one thing left to do."""
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out); a = f'https://github.com/{repo}/actions/workflows/build.yml' if repo else 'https://github.com'; c = {'title': 'Almost there'}
    body = f'<h1>Almost there</h1><p>This site is on. It only needs to know whose records to show.</p><p><a class="b" href="{E(a)}">Open the Run workflow button</a></p><p>Press <strong>Run workflow</strong>, paste a link to any one of your Zenodo records into the box, and press the green button. In a few minutes your records are here.</p><p><a class="b q" href="unzip/">Unzip or check a file</a></p>'
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(c['title'], 'A DepositPages site that is waiting for one link.', body, base, '')); extras(out, c, base)
def setup(path, link, title, login):
    """What came in through the box on the Run workflow button goes into deposit.json, so that no file has to be edited."""
    c = json.load(open(path, encoding='utf-8'))
    if link:
        if not re.fullmatch(r'(?:https?://)?(?:(?:www\.)?zenodo\.org/records?/|(?:doi\.org/)?10\.5281/zenodo\.)?(\d{1,12})(?:[/?#].*)?', link.strip()): raise Stop('that is not a link to a Zenodo record; it should look like https://zenodo.org/records/1234567')
        c['one_of_my_records'] = link.strip()
        for k in ('owner', 'orcid'): c[k] = ''
        c['records'] = []
    if title.strip(): c['title'] = ' '.join(title.split())[:80]
    if link and login:
        if c.get('for', '').lower() not in ('', login): c['open_any'] = False      # a new copy shows its owner's records and nobody else's, until he says so
        c['for'] = login
    if link or title.strip(): open(path, 'w', encoding='utf-8').write(json.dumps(c, indent=2, ensure_ascii=False) + '\n')
    return c

def readme(path, L, H, base):
    s = open(path, encoding='utf-8').read(); a, b = '<!-- LIST -->', '<!-- /LIST -->'
    if s.count(a) != 1 or s.count(b) != 1: return False
    q = lambda t: re.sub(r'([\\`*_\[\]<>|])', r'\\\1', t); t = ''.join(f'### {h}\n\n' + ''.join(f"- [{q(x['title'])}]({base + x['k'] + '/' if base else 'https://doi.org/' + x['doi']}), DOI [{x['doi']}](https://doi.org/{x['doi']})\n" for x in L if x['group'] == g) + '\n' for g, h in enumerate(H) if any(x['group'] == g for x in L))
    n = s[:s.index(a) + len(a)] + '\n' + t + s[s.index(b):]
    if n != s: open(path, 'w', encoding='utf-8').write(n)
    return True

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--config', default='deposit.json'); ap.add_argument('--out', default='_site'); ap.add_argument('--readme', default='README.md'); ap.add_argument('--base', default=os.environ.get('SITE', '')); ap.add_argument('--api', default='https://zenodo.org/api'); ap.add_argument('--pause', type=float, default=2.0); ap.add_argument('--link', default=os.environ.get('LINK', '')); ap.add_argument('--title', default=os.environ.get('TITLE', '')); ap.add_argument('--repo', default=os.environ.get('GITHUB_REPOSITORY', '')); a = ap.parse_args(argv); login = a.repo.split('/')[0].lower()
    base = a.base.rstrip('/') + '/' if a.base else ''
    try:
        c = setup(a.config, a.link, a.title, login); c['title'] = c.get('title') or 'My records'
        if a.repo and (c.get('for', '').lower() not in ('', login) or not any(c.get(k) for k in ('one_of_my_records', 'owner', 'orcid', 'records'))): welcome(a.out, base, a.repo); print('waiting for a link: press Run workflow and paste one'); return 0
        L, H = build(c, a.api, a.out, base, a.pause)
    except (Stop, urllib.error.URLError, ValueError) as e: print('STOP:', e, '| the site that is up stays as it was'); return 1
    if os.path.exists(a.readme): readme(a.readme, L, H, base)
    print('records', len(L), 'with a live page', sum(x['group'] == 0 for x in L), 'zips that open', sum(x['zips'] for x in L)); s = os.environ.get('GITHUB_STEP_SUMMARY')
    K = c['look']; print('worth a look', len(K))
    for i, t, w in K: print('LOOK', i, '|', short(t), '|', w)
    if s: open(s, 'a', encoding='utf-8').write(f"{len(L)} records, {sum(x['group'] == 0 for x in L)} with a live page. Every file used matched Zenodo's checksum.\n" + ('\n### Worth a look\n\n' + ''.join(f"- [{i}](https://zenodo.org/records/{i}) {E(short(t))}: {E(w)}\n" for i, t, w in K) if K else ''))
    return 0
if __name__ == '__main__': sys.exit(main())
