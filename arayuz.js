// Araç sayfaları: mobilde yapışık sonuç çubuğu, sonuç bağlam satırı, sonuç değişince vurgu,
// kısa seçenekli açılır listeleri dokunmatik düğmelere çevirme.
(function(){
  const slug = location.pathname.split('/').filter(Boolean)[0] || '';
  const sayi = t => { const m = String(t || '').match(/-?[\d.]+(,\d+)?/); return m ? parseFloat(m[0].replace(/\./g, '').replace(',', '.')) : NaN; };
  const tl = n => n.toLocaleString('tr-TR', {maximumFractionDigits: 0});
  const girdi = id => { const e = document.getElementById(id); return e ? sayi(e.value) : NaN; };

  function ana(){
    const h = document.querySelector('#result .hero, #sonuc .hero');
    if (h) return {el: h, k: h.querySelector('.k'), v: h.querySelector('.v')};
    const t = document.querySelector('#tiles .tile.main');
    if (t) return {el: t, k: t.querySelector('.k'), v: t.querySelector('.v')};
    return null;
  }

  // ---- bağlam satırı ----
  const BAGLAM = {
    'maas-hesaplama': () => {
      const net = [...document.querySelectorAll('#tiles .tile')].find(t => /Net maaş/.test(t.textContent));
      const n = net ? sayi(net.querySelector('.v').textContent) : NaN;
      if (!(n > 0)) return '';
      const y27 = (document.getElementById('year') || {}).value === '2027', yil = y27 ? 2027 : 2026, k = n / (y27 ? 36521.1 : 28075.5);
      return k < 1.03 ? `Net maaş, ${yil} net asgari ücret düzeyinde.` : `Net maaş, ${yil} net asgari ücretin <strong>${k.toLocaleString('tr-TR', {maximumFractionDigits: 1})} katı</strong>.`;
    },
    'kidem-tazminati-hesaplama': () => {
      const a = ana(), b = girdi('brut'); const n = a ? sayi(a.v.textContent) : NaN;
      if (!(n > 0 && b > 0)) return '';
      return `Toplam net tutar, son brüt ücretinizin <strong>${(n / b).toLocaleString('tr-TR', {maximumFractionDigits: 1})} katı</strong>.`;
    },
    'emekli-maasi-hesaplama': () => {
      const a = ana(); const n = a ? sayi(a.v.textContent) : NaN;
      if (!(n > 0)) return '';
      return n <= 23552 ? 'Hesaplanan tutar en düşük emekli aylığının (23.552 TL) altında kalıyor; bu durumda taban aylık ödenir.' : `En düşük emekli aylığının (23.552 TL) <strong>${(n / 23552).toLocaleString('tr-TR', {maximumFractionDigits: 1})} katı</strong>.`;
    },
    'ocak-2027-zam-hesaplama': () => {
      const a = ana(); const s = a && a.el.querySelector('.s'); const m = s && s.textContent.match(/aylık artış ([\d.,]+) TL/);
      const n = m ? sayi(m[1]) : NaN;
      if (!(n > 0)) return '';
      return `Bir yılda toplam yaklaşık <strong>+${tl(n * 12)} TL</strong> ek gelir.`;
    },
    'kira-artis-hesaplama': () => {
      const a = ana(), k = girdi('kira'); const n = a ? sayi(a.v.textContent) : NaN;
      if (!(n > 0 && k > 0 && n > k)) return '';
      return `Aylık <strong>+${tl(n - k)} TL</strong>, bir kira yılında +${tl((n - k) * 12)} TL fazla ödeme.`;
    },
  };

  let sonDeger = null, ilk = true;
  function guncelle(){
    const a = ana(); if (!a || !a.v) return;
    // bağlam
    const f = BAGLAM[slug];
    if (f){
      let b = document.getElementById('baglam'); const html = f();
      if (html){
        if (!b){ b = document.createElement('div'); b.id = 'baglam'; b.className = 'baglam'; }
        const yer = a.el.classList.contains('tile') ? a.el.closest('.result') || a.el : a.el;
        if (b.parentNode !== yer.parentNode || b.previousElementSibling !== yer) yer.insertAdjacentElement('afterend', b);
        if (b.innerHTML !== html) b.innerHTML = html;
      } else if (b) b.remove();
    }
    // vurgu
    const v = a.v.textContent.trim();
    if (!ilk && v !== sonDeger){ a.el.classList.remove('tazele'); void a.el.offsetWidth; a.el.classList.add('tazele'); }
    sonDeger = v; ilk = false;
    // çubuk
    cubukYaz(a);
  }

  // ---- yapışık sonuç çubuğu (mobil) ----
  const cubuk = document.createElement('div');
  cubuk.id = 'sonucCubuk';
  cubuk.innerHTML = '<div class="sm"><div class="sk"></div><div class="sv"></div></div><button type="button">Detay ↓</button>';
  document.body.appendChild(cubuk);
  let gorunur = true;
  function cubukYaz(a){
    let k = (a.k ? a.k.textContent : 'Sonuç').trim(), v = a.v.textContent.trim();
    const i = v.indexOf(': ');
    if (i > 0 && i < 40){ k = v.slice(0, i); v = v.slice(i + 2); }
    if (cubuk.querySelector('.sk').textContent !== k) cubuk.querySelector('.sk').textContent = k;
    if (cubuk.querySelector('.sv').textContent !== v) cubuk.querySelector('.sv').textContent = v;
    goster();
  }
  function goster(){
    const mobil = window.matchMedia('(max-width:760px)').matches;
    const ac = mobil && !gorunur && ana();
    cubuk.style.display = ac ? 'flex' : 'none';
    document.body.classList.toggle('cubuk-var', !!ac);
  }
  cubuk.querySelector('button').addEventListener('click', () => { const a = ana(); if (a) a.el.scrollIntoView({behavior: 'smooth', block: 'center'}); });
  let izlenen = null;
  const io = new IntersectionObserver(es => { es.forEach(e => { gorunur = e.isIntersecting; }); goster(); }, {threshold: 0.25});
  function izle(){ const a = ana(); if (a && a.el !== izlenen){ if (izlenen) io.unobserve(izlenen); izlenen = a.el; gorunur = false; io.observe(a.el); } }
  window.addEventListener('resize', goster);

  // ---- kısa seçenekli açılır listeler → düğmeler ----
  const donusen = [];
  document.querySelectorAll('main select').forEach(sel => {
    if (sel.closest('#senaryolar') || sel.multiple || sel.hasAttribute('data-liste')) return;   // data-liste: seçenekleri sonradan değişen listeler
    const ops = [...sel.options];
    if (ops.length < 2 || ops.length > 4 || ops.some(o => o.text.trim().length > 22)) return;
    const seg = document.createElement('div'); seg.className = 'seg-oto'; seg.setAttribute('role', 'group');
    ops.forEach(o => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = o.text.trim(); b.dataset.v = o.value;
      b.addEventListener('click', () => { sel.value = o.value; sel.dispatchEvent(new Event('input', {bubbles: true})); sel.dispatchEvent(new Event('change', {bubbles: true})); esitle(); });
      seg.appendChild(b);
    });
    sel.style.display = 'none'; sel.insertAdjacentElement('afterend', seg);
    donusen.push([sel, seg]);
  });
  function esitle(){ donusen.forEach(([sel, seg]) => seg.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.v === sel.value))); }
  document.addEventListener('change', esitle, true);
  esitle();

  // ---- izleme ----
  const kok = document.querySelector('main') || document.body;
  let bekle = false;
  new MutationObserver(() => { if (bekle) return; bekle = true; requestAnimationFrame(() => { bekle = false; try { izle(); guncelle(); esitle(); } catch(e){} }); })
    .observe(kok, {childList: true, subtree: true, characterData: true});
  try { izle(); guncelle(); } catch(e){}
})();
