/* ============================================================
   بيانات الموقع — محمود رضا
   ------------------------------------------------------------
   كل أغنية ليها سطر هنا. published:true معناها إن الأغنية نزلت
   على يوتيوب وبقت تظهر للزوار في الصفحة الرئيسية وصفحة الفيديوهات.
   published:false معناها إنها مخفية عن الزوار، وظاهرة للمالك بس
   (صفحتها موجودة زي ما هي، مش متشالة).

   لما تنزل أغنية جديدة على يوتيوب:
   خلي published:true وحط لينك يوتيوب في youtube.
   ============================================================ */
window.KAHRA_SONGS = [
  { slug: "ya-amma", title: "يا أمّا أنا تعبان", published: false, youtube: "" },
  { slug: "homa-el-sabab", title: "هما السبب", published: false, youtube: "" },
  { slug: "qalouli-nesik", title: "قالولي نسيك", published: false, youtube: "" },
  { slug: "zekrayat", title: "الذكريات", published: false, youtube: "" },
  { slug: "ana-ashmawy", title: "انا عشماوي", published: false, youtube: "https://www.youtube.com/watch?v=sZUAlPIvEPQ" },
  { slug: "el-wagaa", title: "الوجع", published: false, youtube: "" },
  { slug: "enti-el-qadar", title: "انتي القدر", published: false, youtube: "" },
  { slug: "ana-meen", title: "انا مين", published: false, youtube: "" }
];

/* بصمة مفتاح المالك (المفتاح نفسه مش موجود هنا) */
window.KAHRA_OWNER_HASH = "dfc12484d515d33d9d0ff8516819fc79f0eaa7edfa8b00db62e1eb4ea3acee28";

/* ---------------- الكود ---------------- */
(function () {
  var SONGS = window.KAHRA_SONGS || [];
  var OWNER_HASH = window.KAHRA_OWNER_HASH || '';
  var OWNER_STORE = 'kahraba-owner';
  var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';

  var published = {};
  for (var i = 0; i < SONGS.length; i++) { if (SONGS[i].published) published[SONGS[i].slug] = SONGS[i]; }
  function isPublished(slug) { return Object.prototype.hasOwnProperty.call(published, slug); }
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR_DIGITS.charAt(+d); }); }

  function videoPhrase(n) {
    if (n === 0) return 'مفيش فيديوهات لسه';
    if (n === 1) return 'فيديو واحد';
    if (n === 2) return 'فيديوين';
    if (n <= 10) return ar(n) + ' فيديوهات';
    return ar(n) + ' فيديو';
  }

  /* ---------- وضع المالك ---------- */
  var owner = false;
  try { owner = window.localStorage.getItem(OWNER_STORE) === '1'; } catch (e) {}

  var keyMatch = /(?:^|[#&])owner=([0-9A-Za-z_-]{16,})/.exec(window.location.hash || '');
  if (keyMatch) {
    if (OWNER_HASH && sha256hex(keyMatch[1]) === OWNER_HASH) {
      try { window.localStorage.setItem(OWNER_STORE, '1'); } catch (e) {}
      owner = true;
    }
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  }
  window.KAHRA_IS_OWNER = owner;

  function addOwnerBar() {
    if (!owner) return;
    var links = document.querySelector('.arw-nav-links');
    if (!links || document.getElementById('kahra-owner-badge')) return;
    var badge = document.createElement('span');
    badge.id = 'kahra-owner-badge';
    badge.textContent = 'وضع المالك';
    badge.style.cssText = 'font-size:10.5px;letter-spacing:.06em;color:#8f8880;align-self:center';
    links.appendChild(badge);
    var out = document.createElement('a');
    out.href = '#';
    out.textContent = 'خروج';
    out.style.cssText = 'font-size:10.5px;letter-spacing:.06em;color:#8f8880;align-self:center;text-decoration:underline';
    out.addEventListener('click', function (ev) {
      ev.preventDefault();
      try { window.localStorage.removeItem(OWNER_STORE); } catch (e) {}
      window.location.href = window.location.pathname;
    });
    links.appendChild(out);
  }

  /* ---------- صفحة أغنية ---------- */
  var songMatch = /song-([a-z0-9-]+)\.html$/.exec(window.location.pathname);
  if (songMatch) {
    var slug = songMatch[1];
    if (!owner && !isPublished(slug)) { window.location.replace('index.html'); return; }
    if (!owner) {
      var pagerItems = document.querySelectorAll('.arw-pager-item');
      var shown = 0;
      for (var p = 0; p < pagerItems.length; p++) {
        var pm = /song-([a-z0-9-]+)\.html/.exec(pagerItems[p].getAttribute('href') || '');
        if (pm && !isPublished(pm[1])) { pagerItems[p].style.display = 'none'; }
        else { shown++; }
      }
      if (!shown) {
        var pager = document.querySelector('.arw-pager');
        if (pager) pager.style.display = 'none';
      }
    }
    addOwnerBar();
    return;
  }

  /* ---------- صفحات القايمة (الأغاني / الفيديوهات) ---------- */
  var cards = document.querySelectorAll('[data-song]');
  var visible = 0;
  for (var c = 0; c < cards.length; c++) {
    var el = cards[c];
    var s = el.getAttribute('data-song');
    if (owner || isPublished(s)) { el.style.display = ''; visible++; }
    else { el.style.display = 'none'; }
  }

  if (!owner) {
    var statSongs = document.getElementById('arw-stat-songs');
    var statVideos = document.getElementById('arw-stat-videos');
    if (statSongs) statSongs.textContent = ar(visible);
    if (statVideos) statVideos.textContent = ar(visible);
    var tile = document.getElementById('arw-tile-videos');
    if (tile) tile.textContent = videoPhrase(visible) + '، بمدة ولينك لكل واحد';
    var lede = document.getElementById('arw-videos-lede');
    if (lede) {
      lede.textContent = visible === 1
        ? 'فيديو واحد كامل، بيتفرج عليه جوه صفحته.'
        : videoPhrase(visible) + ' كاملة، كل واحد بيتفرج عليه جوه صفحته.';
    }
    if (!visible) {
      var grid = document.querySelector('.arw-grid') || document.querySelector('.arw-vlist');
      if (grid && !document.getElementById('kahra-empty')) {
        var note = document.createElement('p');
        note.id = 'kahra-empty';
        note.textContent = 'مفيش أغاني منشورة لسه.';
        note.style.cssText = 'color:#8f8880;font-size:13px;padding:24px 0';
        grid.parentNode.insertBefore(note, grid.nextSibling);
      }
    }
  }
  addOwnerBar();
})();

/* ---------- SHA-256 (للبصمة بس) ---------- */
function sha256hex(str) {
  var K = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
  ];
  var H = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
  function ror(x, n) { return (x >>> n) | (x << (32 - n)); }

  var bytes = [], i, c;
  for (i = 0; i < str.length; i++) {
    c = str.charCodeAt(i);
    if (c < 0x80) bytes.push(c);
    else if (c < 0x800) bytes.push(0xc0 | (c >> 6), 0x80 | (c & 63));
    else if (c < 0xd800 || c >= 0xe000) bytes.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
    else {
      i++;
      var cp = 0x10000 + (((c & 0x3ff) << 10) | (str.charCodeAt(i) & 0x3ff));
      bytes.push(0xf0 | (cp >> 18), 0x80 | ((cp >> 12) & 63), 0x80 | ((cp >> 6) & 63), 0x80 | (cp & 63));
    }
  }
  var bitLen = bytes.length * 8;
  bytes.push(0x80);
  while (bytes.length % 64 !== 56) bytes.push(0);
  var hi = Math.floor(bitLen / 4294967296), lo = bitLen >>> 0;
  bytes.push((hi >>> 24) & 255, (hi >>> 16) & 255, (hi >>> 8) & 255, hi & 255,
             (lo >>> 24) & 255, (lo >>> 16) & 255, (lo >>> 8) & 255, lo & 255);

  var w = new Array(64);
  for (var off = 0; off < bytes.length; off += 64) {
    for (var t = 0; t < 16; t++) {
      w[t] = (bytes[off + t * 4] << 24) | (bytes[off + t * 4 + 1] << 16) | (bytes[off + t * 4 + 2] << 8) | bytes[off + t * 4 + 3];
    }
    for (t = 16; t < 64; t++) {
      var s0 = ror(w[t - 15], 7) ^ ror(w[t - 15], 18) ^ (w[t - 15] >>> 3);
      var s1 = ror(w[t - 2], 17) ^ ror(w[t - 2], 19) ^ (w[t - 2] >>> 10);
      w[t] = (w[t - 16] + s0 + w[t - 7] + s1) | 0;
    }
    var a = H[0], b = H[1], cc = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
    for (t = 0; t < 64; t++) {
      var S1 = ror(e, 6) ^ ror(e, 11) ^ ror(e, 25);
      var ch = (e & f) ^ (~e & g);
      var t1 = (h + S1 + ch + K[t] + w[t]) | 0;
      var S0 = ror(a, 2) ^ ror(a, 13) ^ ror(a, 22);
      var maj = (a & b) ^ (a & cc) ^ (b & cc);
      var t2 = (S0 + maj) | 0;
      h = g; g = f; f = e; e = (d + t1) | 0; d = cc; cc = b; b = a; a = (t1 + t2) | 0;
    }
    H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + cc) | 0; H[3] = (H[3] + d) | 0;
    H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
  }
  var out = '';
  for (i = 0; i < 8; i++) out += ('00000000' + (H[i] >>> 0).toString(16)).slice(-8);
  return out;
}
