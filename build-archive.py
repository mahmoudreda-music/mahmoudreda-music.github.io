#!/usr/bin/env python3
"""Generate the locked clip-archive pages.
Content lives encrypted in data/*.bin (made by encrypt-clips.mjs); the page holds no
cards, stills or file names until the password unlocks it in the browser.
Change the password in ONE place: ARCHIVE_PASSWORD when running encrypt-clips.mjs,
then rerun both scripts."""
import pathlib, time

TOKEN = 'k7m2x9q4t6v8b3n1'
OUT = pathlib.Path('/downloads/archive-static/a') / TOKEN

PAGE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
body{{background:#0b0b0c;color:#f4efea;font-family:system-ui,'Segoe UI',Tahoma,sans-serif;margin:0;padding:26px 14px 70px;line-height:1.6}}
h1{{font-size:20px;margin:0 0 6px}}p.lede{{color:#b9b2ab;font-size:13px;margin:0 0 16px}}
#gate{{max-width:320px;margin:14vh auto 0;text-align:center}}
#gate input{{width:100%;box-sizing:border-box;background:#141416;border:1px solid rgba(244,239,234,.25);color:#f4efea;font:inherit;font-size:16px;padding:11px 12px;border-radius:4px;margin:14px 0 10px}}
#gate button{{width:100%;background:#f4efea;color:#0b0b0c;border:0;font:inherit;font-size:15px;padding:11px 12px;border-radius:4px;cursor:pointer}}
#gate .err{{color:#e08a7a;font-size:12.5px;min-height:18px;margin-top:8px}}
nav.tabs{{display:flex;gap:14px;margin:0 0 20px;font-size:13px}}nav.tabs a{{color:#8f8880;text-decoration:none;padding-bottom:3px}}
nav.tabs a.on{{color:#f4efea;border-bottom:1px solid #f4efea}}
.song{{border-top:1px solid rgba(244,239,234,.14);padding:20px 0}}
.song h2{{font-size:16px;margin:0}}.meta{{color:#8f8880;font-size:12px;margin:2px 0 12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px}}
.clip{{margin:0;background:#141416;border:1px solid rgba(244,239,234,.09)}}
.shot{{position:relative;aspect-ratio:9/16;background:#1b1b1e;overflow:hidden}}
.shot img{{width:100%;height:100%;object-fit:cover;display:block}}
.shot video{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000}}
.num{{position:absolute;top:6px;inset-inline-start:6px;background:rgba(0,0,0,.66);font-size:11px;padding:2px 6px;border-radius:3px}}
figcaption{{padding:8px 9px;font-size:11.5px;color:#cfc7c0;display:flex;flex-direction:column;gap:5px}}
figcaption b{{font-weight:600;color:#f4efea;font-size:12px}}
button.play{{align-self:flex-start;color:#0b0b0c;background:#f4efea;border:0;cursor:pointer;font:inherit;padding:3px 10px;border-radius:3px;font-size:11px}}
.fn{{color:#6f6862;font-size:10px;word-break:break-all}}
.earlier{{color:#8f8880;font-size:10.5px;line-height:1.5}}
.pager{{display:flex;gap:12px;align-items:center;justify-content:center;margin:14px 0 0;font-size:12px}}
.pager button{{background:none;border:1px solid rgba(244,239,234,.3);color:#f4efea;border-radius:3px;padding:4px 12px;font:inherit;cursor:pointer}}
.pager button[disabled]{{opacity:.4}}
.empty{{color:#8f8880;font-size:12.5px}}
</style></head><body>
<h1>{title}</h1><p class="lede">{lede}</p>
<div id="gate">
  <p style="color:#b9b2ab;font-size:13px;margin:0">الصفحة دي بكلمة سر.</p>
  <form id="f" autocomplete="off">
    <input id="pw" type="password" inputmode="text" placeholder="كلمة السر" aria-label="كلمة السر" autocomplete="current-password">
    <button type="submit">افتح</button>
  </form>
  <p class="err" id="err"></p>
</div>
<nav class="tabs" id="tabs" hidden><a href="index.html" class="{used_on}">المقاطع المستخدمة</a><a href="unused.html" class="{unused_on}">اللي مااتستخدمتش</a></nav>
<div id="app"></div>
<script>
(function () {{
  var KIND = '{kind}';
  var VERSION = '{version}';
  var STORE = 'kh_arch_key';
  var SALT = Uint8Array.from('6b6168726162616172636869766573616c74'.match(/../g).map(function (h) {{ return parseInt(h, 16); }}));
  var gate = document.getElementById('gate');
  var app = document.getElementById('app');
  var tabs = document.getElementById('tabs');
  var err = document.getElementById('err');
  var current = null;

  function ar(n) {{ return String(n).replace(/[0-9]/g, function (d) {{ return '٠١٢٣٤٥٦٧٨٩'[+d]; }}); }}
  function el(tag, cls, text) {{ var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }}

  function keyFromB64(b64) {{
    var raw = atob(b64); var buf = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) buf[i] = raw.charCodeAt(i);
    return crypto.subtle.importKey('raw', buf, {{ name: 'AES-GCM' }}, false, ['decrypt']);
  }}
  function deriveKey(pw) {{
    var enc = new TextEncoder();
    return crypto.subtle.importKey('raw', enc.encode(pw), {{ name: 'PBKDF2' }}, false, ['deriveKey'])
      .then(function (base) {{
        return crypto.subtle.deriveKey(
          {{ name: 'PBKDF2', salt: SALT, iterations: 200000, hash: 'SHA-256' }},
          base, {{ name: 'AES-GCM', length: 256 }}, true, ['decrypt']);
      }});
  }}
  function decryptWith(key, ab) {{
    var u8 = new Uint8Array(ab);
    var sl = SALT.length;
    var iv = u8.slice(sl, sl + 12), tag = u8.slice(sl + 12, sl + 28), ct = u8.slice(sl + 28);
    var packed = new Uint8Array(ct.length + tag.length);
    packed.set(ct, 0); packed.set(tag, ct.length);
    return crypto.subtle.decrypt({{ name: 'AES-GCM', iv: iv }}, key, packed);
  }}

  function stopCurrent() {{
    if (!current) return;
    try {{ current.video.pause(); }} catch (e) {{}}
    current.video.removeAttribute('src'); current.video.load();
    current.video.hidden = true; if (current.img) current.img.hidden = false;
    current.btn.textContent = 'شغّل هنا'; current = null;
  }}

  function card(c, earlier) {{
    var fig = el('figure', 'clip');
    var shot = el('div', 'shot');
    if (c.thumb) {{
      var img = el('img'); img.src = 'thumbs/' + c.thumb; img.alt = 'لقطة ' + c.shot; img.loading = 'lazy'; img.decoding = 'async';
      shot.appendChild(img);
    }}
    var num = el('span', 'num', 'لقطة ' + c.shot); shot.appendChild(num);
    var video = document.createElement('video');
    video.className = 'v'; video.preload = 'none'; video.controls = true; video.playsInline = true; video.hidden = true;
    if (c.thumb) video.poster = 'thumbs/' + c.thumb;
    shot.appendChild(video);
    fig.appendChild(shot);

    var cap = el('figcaption');
    cap.appendChild(el('b', null, c.state));
    if (earlier) cap.appendChild(el('span', 'earlier', 'نسخة أقدم من نفس اللقطة، المعتمدة على صفحة المستخدمة'));
    if (c.asset) {{
      var btn = el('button', 'play', 'شغّل هنا'); btn.type = 'button';
      btn.addEventListener('click', function () {{
        if (current && current.video === video) {{ stopCurrent(); return; }}
        stopCurrent();
        video.hidden = false; if (c.thumb) shot.querySelector('img').hidden = true;
        video.preload = 'metadata'; video.src = c.asset;
        btn.textContent = 'اقفل';
        current = {{ video: video, img: shot.querySelector('img'), btn: btn }};
      }});
      cap.appendChild(btn);
    }}
    cap.appendChild(el('span', 'fn', c.file));
    fig.appendChild(cap);
    return fig;
  }}

  function render(data) {{
    app.textContent = '';
    var usedShots = {{}};
    data.songs.forEach(function (s) {{ s.items.forEach(function (c) {{ if (KIND === 'used') usedShots[c.shot] = 1; }}); }});
    data.songs.forEach(function (s) {{
      var sec = el('section', 'song');
      sec.appendChild(el('h2', null, s.title));
      sec.appendChild(el('p', 'meta', ar(s.items.length) + ' مقطع'));
      var grid = el('div', 'grid');
      s.items.forEach(function (c) {{ grid.appendChild(card(c, KIND === 'unused' && usedShots[c.shot])); }});
      sec.appendChild(grid);
      if (s.items.length > 12) {{
        var pager = el('nav', 'pager');
        var prev = el('button', null, 'السابق'); prev.type = 'button';
        var pos = el('span', 'pos'); var next = el('button', null, 'التالي'); next.type = 'button';
        pager.appendChild(prev); pager.appendChild(pos); pager.appendChild(next);
        sec.appendChild(pager);
        var page = 0, pages = Math.ceil(s.items.length / 12);
        var cards = Array.prototype.slice.call(grid.children);
        function paint() {{
          cards.forEach(function (c, i) {{ c.style.display = (i >= page * 12 && i < (page + 1) * 12) ? '' : 'none'; }});
          pos.textContent = ar(page + 1) + ' / ' + ar(pages);
          prev.disabled = page === 0; next.disabled = page === pages - 1;
        }}
        prev.addEventListener('click', function () {{ if (page > 0) {{ page--; stopCurrent(); paint(); }} }});
        next.addEventListener('click', function () {{ if (page < pages - 1) {{ page++; stopCurrent(); paint(); }} }});
        paint();
      }}
      app.appendChild(sec);
    }});
    gate.hidden = true; tabs.hidden = false;
  }}

  function unlock(key) {{
    return fetch('data/' + KIND + '.bin?v=' + VERSION, {{ cache: 'no-store' }})
      .then(function (r) {{ return r.arrayBuffer(); }})
      .then(function (buf) {{ return decryptWith(key, buf); }})
      .then(function (plain) {{ render(JSON.parse(new TextDecoder().decode(plain))); return true; }});
  }}

  // remembered device: the derived key only, never the password in clear
  var stored = null;
  try {{ stored = localStorage.getItem(STORE); }} catch (e) {{}}
  if (stored) {{
    keyFromB64(stored).then(function (k) {{ return unlock(k); }})
      .catch(function (e) {{ console.error('remembered unlock failed', e && e.message); }});
  }}

  document.getElementById('f').addEventListener('submit', function (e) {{
    e.preventDefault();
    var pw = document.getElementById('pw').value;
    if (!pw) return;
    err.textContent = '';
    deriveKey(pw).then(function (k) {{
      return unlock(k).then(function () {{
        return crypto.subtle.exportKey('raw', k).then(function (raw) {{
          var b = btoa(String.fromCharCode.apply(null, new Uint8Array(raw)));
          try {{ localStorage.setItem(STORE, b); }} catch (e) {{}}
        }});
      }});
    }}).catch(function (e) {{ console.error('unlock failed', e && e.message); err.textContent = 'كلمة السر مش صح.'; }});
  }});
}})();
</script>
</body></html>"""

version = str(int(time.time()))
for kind, title, lede, used_on, unused_on, fname in [
    ('used', 'المقاطع المستخدمة', 'كل مقطع اتولّد ودخل في الفيديو النهائي، بالأغنية ورقم اللقطة وحالتها.', 'on', '', 'index.html'),
    ('unused', 'المقاطع اللي مااتستخدمتش', 'كل مقطع اتولّد وماوصلش للفيديو النهائي، بالأغنية ورقم اللقطة وحالتها.', '', 'on', 'unused.html'),
]:
    (OUT / fname).write_text(PAGE.format(title=title, lede=lede, kind=kind, used_on=used_on, unused_on=unused_on, version=version), encoding='utf-8')
    print('wrote', OUT / fname)
