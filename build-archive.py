#!/usr/bin/env python3
"""Generate the unlisted clip-archive pages from /downloads/clips-file/src/clips.json.
Run: python3 build-archive.py   (writes a/<TOKEN>/index.html and unused.html)"""
import json, pathlib, html

TOKEN = 'k7m2x9q4t6v8b3n1'
ROOT = pathlib.Path('/downloads/archive-static')
OUT = ROOT / 'a' / TOKEN
DATA = json.load(open('/downloads/clips-file/src/clips.json', encoding='utf-8'))
PER_PAGE = 12

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def card(c, earlier=False):
    thumb = f"thumbs/{html.escape(c['thumb'])}" if c.get('thumb') else ''
    poster = f' poster="{thumb}"' if thumb else ''
    img = (f'<img src="{thumb}" alt="لقطة {html.escape(c["shot"])}" loading="lazy" decoding="async">' if thumb else '<span class="ph"></span>')
    play = (f'<button class="play" data-src="{html.escape(c["asset"])}"{poster}>شغّل هنا</button>' if c.get('asset') else '')
    return f"""<figure class="clip" data-shot="{html.escape(c['shot'])}">
  <div class="shot">{img}<span class="num">لقطة {html.escape(c['shot'])}</span><video class="v" preload="none" playsinline controls hidden{poster}></video></div>
  <figcaption><b>{html.escape(c['state'])}</b>{'<span class="earlier">نسخة أقدم من نفس اللقطة، المعتمدة على صفحة المستخدمة</span>' if earlier else ''}{play}<span class="fn">{html.escape(c['file'])}</span></figcaption>
</figure>"""

def page(title, lede, songs, kind, other):
    sections = []
    for s in songs:
        items = s[kind]
        if not items:
            continue
        used_shots = {x['shot'] for x in s['used']}
        cards = '\n'.join(card(c, earlier=(kind == 'unused' and c['shot'] in used_shots)) for c in items)
        sections.append(f"""<section class="song" data-song="{html.escape(s['slug'])}">
<h2>{html.escape(s['title'])}</h2><p class="meta">{ar(len(items))} مقطع</p>
<div class="grid">{cards}</div>
<nav class="pager" hidden><button class="prev">السابق</button><span class="pos"></span><button class="next">التالي</button></nav>
</section>""")
    if not sections:
        sections.append('<p class="empty">مفيش مقاطع متسجلة هنا لحد الآن.</p>')
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
body{{background:#0b0b0c;color:#f4efea;font-family:system-ui,'Segoe UI',Tahoma,sans-serif;margin:0;padding:26px 14px 70px;line-height:1.6}}
h1{{font-size:20px;margin:0 0 6px}}p.lede{{color:#b9b2ab;font-size:13px;margin:0 0 16px}}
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
.empty{{color:#8f8880;font-size:12.5px}}
</style></head><body>
<h1>{title}</h1><p class="lede">{lede}</p>
<nav class="tabs"><a href="index.html" class="{'on' if kind=='used' else ''}">المقاطع المستخدمة</a><a href="unused.html" class="{'on' if kind=='unused' else ''}">اللي مااتستخدمتش</a></nav>
{''.join(sections)}
<script>
// one clip at a time, never autoplay, nothing preloads
var current = null;
function ar(n) {{ return String(n).replace(/[0-9]/g, function (d) {{ return '٠١٢٣٤٥٦٧٨٩'[+d]; }}); }}
function stopCurrent() {{
  if (!current) return;
  try {{ current.video.pause(); }} catch (e) {{}}
  current.video.pause();
  current.video.removeAttribute('src');
  current.video.load();
  current.video.hidden = true;
  current.img.hidden = false;
  current.btn.textContent = 'شغّل هنا';
  current = null;
}}
document.addEventListener('click', function (e) {{
  var btn = e.target.closest('button.play');
  if (!btn) return;
  var fig = btn.closest('.clip');
  var video = fig.querySelector('video.v');
  var img = fig.querySelector('.shot img');
  if (current && current.video === video) {{ stopCurrent(); return; }}
  stopCurrent();
  video.hidden = false;
  if (img) img.hidden = true;
  video.preload = 'metadata';
  video.src = btn.dataset.src;
  btn.textContent = 'اقفل';
  current = {{ video: video, img: img, btn: btn }};
  // no autoplay: the clip waits for him to press play on the player itself
}});
// pagination: at most 12 cards per page on a phone
document.querySelectorAll('section.song').forEach(function (section) {{
  var grid = section.querySelector('.grid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.children);
  if (cards.length <= {PER_PAGE}) return;
  var pager = section.querySelector('.pager');
  pager.hidden = false;
  var page = 0;
  var pages = Math.ceil(cards.length / {PER_PAGE});
  function render() {{
    cards.forEach(function (c, i) {{ c.style.display = (i >= page * {PER_PAGE} && i < (page + 1) * {PER_PAGE}) ? '' : 'none'; }});
    pager.querySelector('.pos').textContent = ar(page + 1) + ' / ' + ar(pages);
    pager.querySelector('.prev').disabled = page === 0;
    pager.querySelector('.next').disabled = page === pages - 1;
  }}
  pager.querySelector('.prev').addEventListener('click', function () {{ if (page > 0) {{ page--; stopCurrent(); render(); }} }});
  pager.querySelector('.next').addEventListener('click', function () {{ if (page < pages - 1) {{ page++; stopCurrent(); render(); }} }});
  render();
}});
</script>
</body></html>"""

(OUT / 'index.html').write_text(page('المقاطع المستخدمة', 'كل مقطع اتولّد ودخل في الفيديو النهائي، بالأغنية ورقم اللقطة وحالتها.', DATA['songs'], 'used', 'unused.html'), encoding='utf-8')
(OUT / 'unused.html').write_text(page('المقاطع اللي مااتستخدمتش', 'كل مقطع اتولّد وماوصلش للفيديو النهائي، بالأغنية ورقم اللقطة وحالتها.', DATA['songs'], 'unused', 'index.html'), encoding='utf-8')
print('wrote', OUT)
