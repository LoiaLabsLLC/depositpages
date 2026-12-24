// Made by Loia Labs LLC. Licence: MIT, in LICENSE.
// Opens a zip in the browser, a phone's too, and nothing leaves the device. First the arithmetic (inflate, CRC-32, MD5, the
// zip's own list), then the page. Every file taken out is tested against the CRC-32 the zip holds for it, so a slip in the
// inflate below cannot pass. No library. In Node, module.exports gives the arithmetic to tools/test_unzip.js.
const Unzip = (() => {
  const BASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], MORE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  const FAR = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], FARB = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
  const ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15], fail = t => { throw new Error(t) };
  function table(L) {                                            // code lengths to one lookup table: symbol * 16 + length
    const n = new Array(16).fill(0), next = []; let top = 0, left = 1, code = 0; for (const l of L) { n[l]++; if (l > top) top = l } n[0] = 0;
    for (let i = 1; i < 16; i++) { left = left * 2 - n[i]; if (left < 0) fail('the packed data is damaged'); code = code + n[i - 1] << 1; next[i] = code }
    const T = new Uint32Array(1 << top); L.forEach((l, s) => { if (!l) return; let c = next[l]++, r = 0; for (let i = 0; i < l; i++) { r = r << 1 | c & 1; c >>= 1 } for (let k = r; k < T.length; k += 1 << l) T[k] = s << 4 | l }); return T
  }
  let fixed;
  function inflate(b, size) {                                    // raw deflate, RFC 1951, into exactly `size` bytes
    const out = new Uint8Array(size); let p = 0, o = 0, hold = 0, have = 0, last;
    const need = n => { while (have < n) { hold |= (b[p++] || 0) << have; have += 8 } if (p - (have >> 3) > b.length) fail('the packed data ends too soon') };
    const bits = n => { if (!n) return 0; need(n); const v = hold & (1 << n) - 1; hold >>>= n; have -= n; return v };
    const sym = T => { while (have < 15) { hold |= (b[p++] || 0) << have; have += 8 } const e = T[hold & T.length - 1]; if (!e) fail('the packed data is damaged'); hold >>>= e & 15; have -= e & 15; if (p - (have >> 3) > b.length) fail('the packed data ends too soon'); return e >> 4 };
    do {
      last = bits(1); const kind = bits(2);
      if (kind == 0) { bits(have & 7); const n = bits(16), m = bits(16); if ((n ^ m) != 65535) fail('the packed data is damaged'); p -= have >> 3; hold = have = 0; if (p + n > b.length || o + n > size) fail('the packed data does not have the length the zip gives'); out.set(b.subarray(p, p + n), o); p += n; o += n; continue }
      if (kind == 3) fail('the packed data is damaged');
      let A, B;
      if (kind == 1) { fixed = fixed || [table(Array.from({ length: 288 }, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8)), table(new Array(30).fill(5))]; [A, B] = fixed }
      else {
        const h = bits(5) + 257, d = bits(5) + 1, c = bits(4) + 4, K = new Array(19).fill(0), L = []; for (let i = 0; i < c; i++) K[ORDER[i]] = bits(3); const T = table(K);
        while (L.length < h + d) { const s = sym(T); if (s < 16) L.push(s); else { if (s == 16 && !L.length) fail('the packed data is damaged'); const v = s == 16 ? L[L.length - 1] : 0; for (let i = s == 16 ? 3 + bits(2) : s == 17 ? 3 + bits(3) : 11 + bits(7); i--;) L.push(v) } }
        if (L.length != h + d) fail('the packed data is damaged'); A = table(L.slice(0, h)); B = table(L.slice(h))
      }
      for (;;) {
        const s = sym(A); if (s < 256) { if (o >= size) fail('the packed data does not have the length the zip gives'); out[o++] = s; continue } if (s == 256) break; if (s > 285) fail('the packed data is damaged');
        const n = BASE[s - 257] + bits(MORE[s - 257]), f = sym(B); if (f > 29) fail('the packed data is damaged'); const far = FAR[f] + bits(FARB[f]); if (far > o) fail('the packed data is damaged'); if (o + n > size) fail('the packed data does not have the length the zip gives');
        for (let i = 0; i < n; i++, o++) out[o] = out[o - far]
      }
    } while (!last);
    if (o != size) fail('the packed data does not have the length the zip gives'); return out
  }
  const C = Uint32Array.from({ length: 256 }, (_, i) => { for (let k = 0; k < 8; k++) i = i & 1 ? i >>> 1 ^ 0xedb88320 : i >>> 1; return i >>> 0 });
  const crc = b => { let c = -1; for (let i = 0; i < b.length; i++) c = C[(c ^ b[i]) & 255] ^ c >>> 8; return ~c >>> 0 };
  const hex = b => Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
  const K = Int32Array.from({ length: 64 }, (_, i) => Math.floor(Math.abs(Math.sin(i + 1)) * 2 ** 32)), S = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
  async function md5(src) {                                      // RFC 1321, 4 MB at a time, so a large file fits a small phone
    let a0 = 0x67452301, b0 = 0xefcdab89 | 0, c0 = 0x98badcfe | 0, d0 = 0x10325476; const STEP = 1 << 22;
    const run = p => { const v = new DataView(p.buffer, p.byteOffset, p.length); for (let o = 0; o < p.length; o += 64) { let A = a0, B = b0, X = c0, D = d0; for (let i = 0; i < 64; i++) { let f, g; if (i < 16) { f = B & X | ~B & D; g = i } else if (i < 32) { f = D & B | ~D & X; g = (5 * i + 1) % 16 } else if (i < 48) { f = B ^ X ^ D; g = (3 * i + 5) % 16 } else { f = X ^ (B | ~D); g = 7 * i % 16 } f = f + A + K[i] + v.getInt32(o + 4 * g, true) | 0; A = D; D = X; X = B; const s = S[(i >> 4) * 4 + i % 4]; B = B + (f << s | f >>> 32 - s) | 0 } a0 = a0 + A | 0; b0 = b0 + B | 0; c0 = c0 + X | 0; d0 = d0 + D | 0 } };
    let at = 0; for (; src.size - at >= STEP; at += STEP) run(await src.read(at, at + STEP));
    const r = await src.read(at, src.size), p = new Uint8Array(((r.length + 8 >>> 6) + 1) * 64), v = new DataView(p.buffer); p.set(r); p[r.length] = 128; v.setUint32(p.length - 8, src.size * 8 >>> 0, true); v.setUint32(p.length - 4, Math.floor(src.size / 2 ** 29), true); run(p);
    const w = new DataView(new ArrayBuffer(16)); [a0, b0, c0, d0].forEach((x, i) => w.setInt32(4 * i, x, true)); return hex(new Uint8Array(w.buffer))
  }
  const sha = async b => hex(new Uint8Array(await crypto.subtle.digest('SHA-256', b)));
  const ofBytes = b => ({ size: b.length, read: async (x, y) => b.subarray(x, y) }), ofFile = f => ({ size: f.size, read: async (x, y) => new Uint8Array(await f.slice(x, y).arrayBuffer()) });
  const ofParts = (u, size, ask = fetch) => ({ size, parts: true, read: async (x, y) => {      // a zip far away: only the bytes asked for are fetched
    y = Math.min(y, size); if (x >= y) return new Uint8Array(0); const r = await ask(u, { headers: { Range: `bytes=${x}-${y - 1}` } });
    if (r.status != 206) { if (r.body && r.body.cancel) r.body.cancel(); fail(r.status == 429 ? 'Zenodo asks for a pause; try again in a minute' : 'parts of a large zip are not handed over just now (answer ' + r.status + ')') }
    const b = new Uint8Array(await r.arrayBuffer()); if (b.length != y - x) fail('a part came back with the wrong length'); return b } });
  function record(t) {                                           // the number of a Zenodo record in a link, a DOI or by itself, and the file named after it, if any
    t = String(t).trim(); if (/sandbox\.zenodo/i.test(t)) return null;
    const m = /(?:^|[/.\s])zenodo\.org\/(?:api\/)?records?\/(\d{1,12})(?!\d)(?:\/(?:files|preview)\/([^?#\s]+))?/i.exec(t) || /(?:^|[/\s:])10\.5281\/zenodo\.(\d{1,12})(?!\d)/i.exec(t) || /^#?(\d{1,12})(?:\/([^?#]+))?$/.exec(t); if (!m) return null;
    let f = (m[2] || '').replace(/\/content$/, ''); try { f = decodeURIComponent(f) } catch (e) { } return { id: m[1], file: f }
  }
  const words = (b, utf) => { try { return new TextDecoder('utf-8', { fatal: !utf }).decode(b) } catch (e) { return new TextDecoder('latin1').decode(b) } };
  async function list(src) {                                     // the zip's own list, read from its end; only that much is read
    const from = Math.max(0, src.size - 65557), t = await src.read(from, src.size), v = new DataView(t.buffer, t.byteOffset, t.length); let e = t.length - 22;
    while (e >= 0 && !(v.getUint32(e, true) == 0x06054b50 && e + 22 + v.getUint16(e + 20, true) <= t.length)) e--; if (e < 0) fail('this is not a zip, or its end is missing');
    const n = v.getUint16(e + 10, true), len = v.getUint32(e + 12, true), off = v.getUint32(e + 16, true); if (n == 65535 || off == 0xffffffff || len == 0xffffffff) fail('this zip is of the very large kind (zip64), which this page does not open');
    const shift = from + e - len - off; if (shift < 0) fail('the list of the zip is damaged'); const d = await src.read(from + e - len, from + e), w = new DataView(d.buffer, d.byteOffset, d.length), L = [];
    for (let i = 0, p = 0; i < n; i++) {
      if (p + 46 > d.length || w.getUint32(p, true) != 0x02014b50) fail('the list of the zip is damaged'); const f = w.getUint16(p + 8, true), a = w.getUint16(p + 28, true), name = words(d.subarray(p + 46, p + 46 + a), f & 0x800).replace(/\\/g, '/');
      if (!name.endsWith('/')) L.push({ name, how: w.getUint16(p + 10, true), locked: !!(f & 1), crc: w.getUint32(p + 16, true), packed: w.getUint32(p + 20, true), size: w.getUint32(p + 24, true), at: w.getUint32(p + 42, true) + shift }); p += 46 + a + w.getUint16(p + 30, true) + w.getUint16(p + 32, true)
    } return L
  }
  const MOST = 300 * 2 ** 20;
  async function take(src, e) {                                  // one file out of the zip, tested against its CRC-32
    if (e.locked) fail('it is locked with a password'); if (e.how != 0 && e.how != 8) fail('it is packed in a way this page does not know (method ' + e.how + ')'); if (e.size > MOST) fail('it is over 300 MB unpacked');
    const h = await src.read(e.at, e.at + 30); if (h.length < 30 || h[0] != 80 || h[1] != 75 || h[2] != 3 || h[3] != 4) fail('the zip is damaged here'); const s = e.at + 30 + h[26] + 256 * h[27] + h[28] + 256 * h[29], b = await src.read(s, s + e.packed); if (b.length != e.packed) fail('the packed data ends too soon');
    const o = e.how ? inflate(b, e.size) : b; if (o.length != e.size || crc(o) != e.crc) fail('its checksum is not the one the zip holds: the file is damaged'); return o
  }
  const sums = /(^|\/)(sha256sums?|md5sums?|checksums?|manifest-(sha256|md5))(\.txt)?$/i;
  async function test(src, L, step = () => { }) {                // every file whole, and every line of the list of checksums inside, if there is one
    const r = { files: L.length, whole: 0, bad: [], list: null, listed: 0, same: 0, wrong: [], missing: [] }, at = new Map(L.map(e => [e.name, e])), want = new Map(), m = L.filter(e => sums.test(e.name)).sort((a, b) => a.name.length - b.name.length)[0];
    if (m) { try { r.list = m.name; const dir = m.name.slice(0, m.name.lastIndexOf('/') + 1); for (const l of words(await take(src, m), true).split(/\r?\n/)) { const q = /^\\?([0-9a-f]{32}|[0-9a-f]{64})[ \t]+\*?(.+?)\s*$/i.exec(l); if (q) { const n = dir + q[2].replace(/^\.\//, ''); r.listed++; if (at.has(n)) want.set(n, q[1].toLowerCase()); else r.missing.push(n) } } } catch (x) { r.list = null } }
    for (const [i, e] of L.entries()) { step(i, L.length); try { const b = await take(src, e); r.whole++; const w = want.get(e.name); if (w) { const g = w.length == 32 ? await md5(ofBytes(b)) : await sha(b); if (g == w) r.same++; else r.wrong.push(e.name) } } catch (x) { r.bad.push(e.name + ': ' + x.message) } } return r
  }
  return { inflate, crc, md5, sha, list, take, test, ofBytes, ofFile, ofParts, record }
})();
if (typeof module != 'undefined') module.exports = Unzip;
else {
  const U = Unzip, el = (t, s, ...k) => { const e = document.createElement(t); for (const [a, v] of Object.entries(s || {})) if (a in e && a != 'list') e[a] = v; else e.setAttribute(a, v); e.append(...k); return e }, num = n => n.toLocaleString('en-US'), size = n => n < 1000 ? n + ' bytes' : n < 1e6 ? (n / 1e3).toFixed(n < 1e4 ? 1 : 0) + ' kB' : (n / 1e6).toFixed(1) + ' MB', files = n => num(n) + (n == 1 ? ' file' : ' files'), base = n => n.slice(n.lastIndexOf('/') + 1) || 'file';
  const PIC = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', webp: 'image/webp', svg: 'image/svg+xml' }, WORDS = /\.(txt|md|csv|tsv|json|js|mjs|ts|py|r|jl|lean|c|h|cpp|java|rs|go|sh|tex|bib|yml|yaml|toml|xml|css|log|cff|ini|cfg|sql|ipynb)$|(^|\/)(licen[cs]e|readme|makefile|copying|authors|notice|\.gitignore)$/i, TYPE = { pdf: 'application/pdf', html: 'text/html', csv: 'text/csv', json: 'application/json', zip: 'application/zip', ...PIC }, ext = n => (/\.([^./]+)$/.exec(n) || [, ''])[1].toLowerCase(), type = n => TYPE[ext(n)] || (WORDS.test(n) ? 'text/plain' : 'application/octet-stream');
  const save = (b, n) => { const u = URL.createObjectURL(new Blob([b], { type: 'application/octet-stream' })), a = el('a', { href: u, download: base(n) }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000) };
  const small = (t, f) => { const b = el('button', { type: 'button', className: 'm', textContent: t }); b.onclick = async () => { b.disabled = true; try { await f(b) } finally { b.disabled = false } }; return b };
  const page = b => { const c = b[0] == 255 && b[1] == 254 ? 'utf-16le' : b[0] == 254 && b[1] == 255 ? 'utf-16be' : (/<meta[^>]+charset\s*=\s*["']?\s*([\w-]+)/i.exec(new TextDecoder('latin1').decode(b.subarray(0, 2048))) || [, 'utf-8'])[1]; let t; try { t = new TextDecoder(c).decode(b) } catch (e) { t = new TextDecoder().decode(b) } return (/<base\s/i.test(t) ? '' : '<base href="about:srcdoc">') + t };   // the base keeps a link like #part inside the page; without it a tap on one would lead away
  const frame = (b, n) => { const f = el('iframe', { title: n, sandbox: 'allow-scripts allow-popups allow-popups-to-escape-sandbox' }); f.srcdoc = page(b); return f };
  function look(b, n, box) {                                     // words as words, pictures as pictures, a page shut in a frame of its own
    const x = ext(n);
    if (x == 'html' || x == 'htm') box.append(el('p', { className: 's', textContent: 'The page runs here, closed off from the rest of this site.' }), frame(b, n));
    else if (PIC[x]) box.append(el('img', { alt: n, src: URL.createObjectURL(new Blob([b], { type: PIC[x] })) }));
    else { const M = 300000, t = new TextDecoder().decode(b.subarray(0, M)); box.append(el('pre', { tabIndex: 0, textContent: t })); if (b.length > M) box.append(el('p', { className: 's', textContent: 'The first 300 kB of ' + size(b.length) + '. Save the file to see the rest.' })) }
  }
  async function show(src, box) {                                // one zip: its files, each with Open and Save, and one test of them all
    let L; try { L = await U.list(src) } catch (e) { box.append(el('p', { textContent: 'It cannot be opened here: ' + e.message + '.' })); return }
    const root = L.length > 1 && L.every(e => e.name.startsWith(L[0].name.split('/')[0] + '/')) ? L[0].name.split('/')[0] + '/' : '', out = el('p', { 'aria-live': 'polite' }), ul = el('ul', { className: 'z' }), bar = el('p'); box.append(el('p', { textContent: files(L.length) + ' inside, ' + size(L.reduce((a, e) => a + e.size, 0)) + ' unpacked.' + (src.parts ? ' Only the parts you ask for are fetched. Each file is tested against the checksum the zip holds for it.' : '') }), bar, out);
    if (!src.parts) bar.append(small('Test every file', async () => { const r = await U.test(src, L, (i, n) => { if (i % 20 == 0) out.textContent = 'Testing ' + (i + 1) + ' of ' + n }); let t = r.bad.length ? 'DAMAGED: ' + r.bad.slice(0, 5).join('; ') + '. ' : ''; t += num(r.whole) + ' of ' + files(r.files) + (r.files == 1 ? ' is' : ' are') + ' whole.'; if (r.list) t += ' The zip carries its own list, ' + base(r.list) + ': ' + num(r.same) + ' of ' + num(r.listed) + ' match it.' + (r.wrong.length ? ' DIFFERENT: ' + r.wrong.slice(0, 5).join(', ') + '.' : '') + (r.missing.length ? ' MISSING: ' + r.missing.slice(0, 5).join(', ') + '.' : ''); out.textContent = t }));
    const all = async () => { const F = []; for (const e of L) F.push([e.name, await U.take(src, e)]); return F };
    if (src.parts) { } else if (window.showDirectoryPicker) bar.append(' ', small('Save all to a folder', async () => { let d, n = 0; try { d = await showDirectoryPicker({ mode: 'readwrite' }) } catch (x) { return } try { for (const e of L) { const P = e.name.split('/'); if (P.some(q => !q || q == '.' || q == '..') || /^[a-z]:/i.test(e.name)) { out.textContent = 'Left out, its name leads outside the folder: ' + e.name; continue } let h = d; for (const q of P.slice(0, -1)) h = await h.getDirectoryHandle(q, { create: true }); const w = await (await h.getFileHandle(P[P.length - 1], { create: true })).createWritable(); await w.write(await U.take(src, e)); await w.close(); n++ } out.textContent = (n == L.length ? '' : out.textContent + '. ') + files(n) + ' saved.' } catch (x) { out.textContent = files(n) + ' saved, then it stopped: ' + x.message + '.' } }));
    else if (navigator.canShare && L.length <= 100 && navigator.canShare({ files: L.map(e => new File([''], base(e.name), { type: type(e.name) })) })) { let F; bar.append(' ', small('Save all', async b => { try { F = F || (await all()).map(([n, q]) => new File([q], base(n), { type: type(n) })); await navigator.share({ files: F }); out.textContent = 'Handed to the phone.' } catch (x) { if (x.name == 'NotAllowedError') b.textContent = 'Ready. Tap again to save all'; else if (x.name != 'AbortError') out.textContent = 'That did not work: ' + x.message + '.' } })) }
    let shown = 0, pick = L; const more = small('Show more', () => add()), row = e => {
      const n = e.name.slice(root.length), i = n.lastIndexOf('/') + 1, v = el('div'), li = el('li', {}, el('span', { className: 'n' }, el('span', { className: 's', textContent: n.slice(0, i) }), n.slice(i), el('span', { className: 's', textContent: '  ' + size(e.size) })), v), say = x => { v.textContent = ''; v.append(el('p', { textContent: 'It cannot be opened: ' + x.message + '.' })) }, btn = el('span', { className: 'w' });
      if (/\.zip$/i.test(n) || WORDS.test(n) || PIC[ext(n)] || /\.html?$/i.test(n)) btn.append(small('Open', async b => { if (v.firstChild) { v.textContent = ''; b.textContent = 'Open'; return } try { const q = await U.take(src, e); if (/\.zip$/i.test(n)) await show(U.ofBytes(q), v); else look(q, n, v); b.textContent = 'Close' } catch (x) { say(x) } }));
      btn.append(small('Save', async () => { try { save(await U.take(src, e), n) } catch (x) { say(x) } })); li.insertBefore(btn, v); return li }, add = () => { for (const e of pick.slice(shown, shown + 100)) ul.append(row(e)); shown = Math.min(pick.length, shown + 100); more.hidden = shown >= pick.length };
    if (L.length > 12) { const q = el('input', { type: 'search', className: 'f', placeholder: 'Find a file inside', 'aria-label': 'Find a file inside', autocomplete: 'off' }); q.oninput = () => { const w = q.value.toLowerCase(); pick = L.filter(e => e.name.toLowerCase().includes(w)); ul.textContent = ''; shown = 0; add() }; box.append(q) }
    box.append(ul, more); add()
  }
  for (const b of document.querySelectorAll('button[data-zip]')) b.onclick = async () => {   // a zip of the record, from this site, set beside Zenodo's checksum first
    const box = b.parentNode.querySelector('.in'); if (box.firstChild) { box.textContent = ''; b.textContent = b.dataset.t; return } b.disabled = true; b.dataset.t = b.textContent; b.textContent = 'Fetching'; try { const r = await fetch(b.dataset.zip); if (!r.ok) throw new Error('the site answered ' + r.status); const src = U.ofBytes(new Uint8Array(await r.arrayBuffer())), [k, w] = b.dataset.sum.split(':'), g = k == 'md5' ? await U.md5(src) : await U.sha(await src.read(0, src.size)); box.append(el('p', { textContent: g == w ? 'The same file as on Zenodo: ' + k + ' ' + g + '.' : 'DIFFERENT from the file on Zenodo: ' + k + ' ' + g + ' here, ' + w + ' there. Use the one on Zenodo.' })); if (g == w) await show(src, box); b.textContent = 'Close' } catch (x) { box.append(el('p', { textContent: 'It could not be read just now: ' + x.message + '.' })); b.textContent = b.dataset.t } b.disabled = false };
  const any = document.getElementById('any'); if (any) {          // any public record, by its link: the reader's own browser asks Zenodo, and a file that is not the one Zenodo lists is not opened
    const API = 'https://zenodo.org/api/records/', told = document.getElementById('told'), out = document.getElementById('rec'), link = document.getElementById('link'), BIG = 25e6, say = t => { told.textContent = t }, text = h => { const d = new DOMParser().parseFromString(h || '', 'text/html').body; d.querySelectorAll('script,style').forEach(x => x.remove()); return d.textContent.replace(/\s+/g, ' ').trim() }, own = document.title; let turn = 0, now = null, stage = null;
    const away = f => API + now.at + '/files/' + encodeURIComponent(f.key) + '/content', shut = () => { if (stage) stage.remove(); stage = null; document.body.style.overflow = '' };
    const bytes = async (f, step) => {                           // one file whole, set beside Zenodo's checksum
      if (f.got) return f.got; const r = await fetch(away(f)); if (!r.ok) throw new Error(r.status == 429 ? 'Zenodo asks for a pause; try again in a minute' : 'Zenodo answered ' + r.status); const b = new Uint8Array(f.size), R = r.body.getReader(); let n = 0;
      for (;;) { const { done, value } = await R.read(); if (done) break; if (n + value.length > f.size) { R.cancel(); throw new Error('more came than Zenodo lists for it') } b.set(value, n); n += value.length; if (step) step(n) }
      const [k, w] = (f.checksum || '').split(':'), g = n != f.size ? '' : k == 'md5' ? await U.md5(U.ofBytes(b)) : await U.sha(b); if (g != w) throw new Error('it is not the file Zenodo lists (' + k + ' ' + (g || 'not whole') + ', and ' + w + ' in the list)'); return f.got = b };
    const share = () => { const b = el('button', { type: 'button', className: 'm', textContent: 'Share' }); b.onclick = async () => { try { if (navigator.share) await navigator.share({ title: document.title, url: location.href }); else { await navigator.clipboard.writeText(location.href); b.textContent = 'Address copied' } } catch (x) { } }; return b };
    const play = async (f, me) => {                              // a page fills the window, under a bar that says whose it is
      const t = f.key + ', ' + size(f.size); say('Fetching ' + t + '.'); let b; try { b = await bytes(f, n => { if (me == turn && f.size > 2e6) say('Fetching ' + t + ': ' + Math.floor(100 * n / f.size) + ' in 100.') }) } catch (x) { if (me == turn) say(f.key + ' was not opened: ' + x.message + '.'); return } if (me != turn) return;
      say(f.key + ' is the same file as on Zenodo: ' + f.checksum.replace(':', ' ') + '.'); const c = el('button', { type: 'button', className: 'm', textContent: 'Close' }); c.onclick = () => { location.hash = now.id };
      stage = el('div', { className: 'stage' }, el('div', { className: 'bar' }, el('span', { textContent: 'Zenodo record ' + now.at + (now.who ? ', ' + now.who : '') + '. Not checked by this site.' }), el('span', { className: 'w' }, share(), c)), frame(b, f.key)); document.body.append(stage); document.body.style.overflow = 'hidden'; document.title = f.key + ', ' + now.title; c.focus() };
    const row = f => { const v = el('div', { className: 'in' }), w = el('span', { className: 'w' }), li = el('li', {}, el('span', { className: 'n' }, f.key, el('span', { className: 's', textContent: '  ' + size(f.size) })), w, v), oops = x => { v.textContent = ''; v.append(el('p', { textContent: 'It was not opened: ' + x.message + '.' })) };
      const toggle = (t, get) => small(t, async b => { if (v.firstChild) { v.textContent = ''; b.textContent = t; return } b.textContent = 'Fetching'; try { await get(); b.textContent = 'Close' } catch (x) { oops(x); b.textContent = t } });
      if (/\.html?$/i.test(f.key)) w.append(el('a', { className: 'b', href: '#' + now.id + '/' + encodeURIComponent(f.key), textContent: 'Open the page' }));
      else if (/\.zip$/i.test(f.key)) w.append(toggle('Look inside', async () => { if (f.size > BIG) await show(U.ofParts(away(f), f.size), v); else { const b = await bytes(f); v.append(el('p', { textContent: 'The same file as on Zenodo: ' + f.checksum.replace(':', ' ') + '.' })); await show(U.ofBytes(b), v) } }));
      else if ((WORDS.test(f.key) || PIC[ext(f.key)]) && f.size <= BIG) w.append(toggle('Open', async () => look(await bytes(f), f.key, v)));
      w.append(' ', el('a', { href: 'https://zenodo.org/records/' + now.at + '/files/' + encodeURIComponent(f.key) + '?download=1', textContent: 'Save' })); return li };
    const go = async () => { const me = ++turn, r = U.record(location.hash); shut(); document.title = now ? now.title : own;
      if (!r) { now = null; out.textContent = ''; document.title = own; say(location.hash.length > 1 ? 'That is not a link to a Zenodo record.' : ''); return }
      if (!now || now.id != r.id) { now = null; out.textContent = ''; say('Asking Zenodo.'); let a, j; try { a = await fetch(API + r.id); if (a.ok) j = await a.json() } catch (x) { if (me == turn) say('Zenodo could not be reached just now. Try again in a minute.'); return } if (me != turn) return;
        if (!a.ok) { say(a.status == 404 || a.status == 410 ? 'Zenodo has no public record with the number ' + r.id + '. A draft or a removed record cannot be opened.' : a.status == 429 ? 'Zenodo asks for a pause. Try again in a minute.' : 'Zenodo answered ' + a.status + '. Try again later.'); return }
        const m = j.metadata || {}, F = Array.isArray(j.files) ? j.files : Object.values((j.files || {}).entries || {}), W = (m.creators || []).map(c => c.name || ((c.person_or_org || {}).name) || ''), kind = f => /\.html?$/i.test(f.key) ? 0 : /\.zip$/i.test(f.key) ? 1 : 2;
        now = { id: r.id, at: String(j.id || r.id), title: text(m.title) || 'Untitled', who: W[0] ? W[0] + (W.length > 1 ? ' and others' : '') : '', files: F.map((f, i) => [f, i]).sort((a, b) => kind(a[0]) - kind(b[0]) || a[1] - b[1]).map(x => x[0]) }; document.title = now.title; link.value = 'https://zenodo.org/records/' + now.at; say(''); const doi = j.doi || (m.doi || '');
        out.append(el('h2', { textContent: now.title }), el('p', { className: 's' }, W.join('; ').replace(/\.$/, '') + '. Version ' + (m.version || '1') + (m.publication_date ? ', ' + m.publication_date : '') + '.' + (m.license && m.license.id ? ' Licence ' + m.license.id + '.' : '') + ' ', el('a', { href: doi ? 'https://doi.org/' + doi : 'https://zenodo.org/records/' + now.at, textContent: doi || 'The record on Zenodo' })), F.length ? el('ul', { className: 'z' }, ...now.files.map(row)) : el('p', { textContent: 'This record shows no files to the public.' }), el('p', {}, share())) }
      if (r.file) { const f = now.files.find(f => f.key == r.file); if (!f) say('This record has no file called ' + r.file + '.'); else if (/\.html?$/i.test(f.key)) await play(f, me) } };
    any.onsubmit = e => { e.preventDefault(); const r = U.record(link.value); if (!r) { say('That is not a link to a Zenodo record. It should look like https://zenodo.org/records/1234567'); return } const h = '#' + r.id + (r.file ? '/' + encodeURIComponent(r.file) : ''); if (location.hash == h) { now = null; go() } else location.hash = h }; window.addEventListener('hashchange', go); go()
  }
  const pick = document.getElementById('pick'); if (pick) {       // files of the reader's own: unpacked and checked on the device
    const res = document.getElementById('mine'), with_ = document.getElementById('with'), told = document.getElementById('told'); let got = [], turn = 0;
    const compare = async () => { const me = ++turn, t = with_.value, H = t.toLowerCase().match(/\b(?:[0-9a-f]{64}|[0-9a-f]{32})\b/g) || [], r = H.length ? null : /zenodo\.(?:org\/(?:records?|deposit|uploads)\/)?(\d{1,12})/i.exec(t); let Z = null; told.textContent = '';
      if (r) { try { const j = await (await fetch('https://zenodo.org/api/records/' + r[1])).json(), q = Array.isArray(j.files) ? j.files : Object.values((j.files || {}).entries || {}); Z = q.map(f => (f.checksum || '').split(':').pop()); if (!Z.length) throw 0 } catch (x) { if (me == turn) told.textContent = 'Zenodo did not give a list for that record. A draft is not public yet: paste the checksums instead.'; return } } else if (t.trim() && !H.length) { told.textContent = 'No checksum and no Zenodo link in that text.' } if (me != turn) return;
      const list = Z || H; for (const g of got) g.v.textContent = !list.length ? '' : list.includes(g.md5) || list.includes(g.sha) ? 'The same: it is in the list.' : 'NOT IN THE LIST. Do not use this copy before you know why.'; if (list.length && got.length) told.textContent = got.filter(g => list.includes(g.md5) || list.includes(g.sha)).length + ' of ' + files(got.length) + ' in the list.' };
    with_.oninput = compare; pick.onchange = async () => { res.textContent = ''; got = []; for (const f of pick.files) { const v = el('strong'), box = el('div', { className: 'in' }), m = el('span', { className: 's', textContent: 'working' }), li = el('li', {}, el('span', { className: 'n', textContent: f.name }), m, v, box); res.append(li); try { const src = U.ofFile(f), h = await U.md5(src); m.textContent = num(f.size) + ' bytes, md5:' + h; got.push({ md5: h, v, sha: f.size < 2 ** 27 && self.crypto && crypto.subtle ? await U.sha(await src.read(0, f.size)) : '' }); const s = await src.read(0, 4); if (/\.zip$/i.test(f.name) || s[0] == 80 && s[1] == 75 && s[2] == 3 && s[3] == 4 && !/\.(docx|xlsx|pptx|epub|jar|apk|odt|ods|odp)$/i.test(f.name)) await show(src, box) } catch (x) { m.textContent = 'It could not be read: ' + x.message } } pick.value = ''; await compare() }
  }
}
