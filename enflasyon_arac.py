from ortak import iskelet
import pathlib

govde = """
  <section class="card"><div class="grid">
    <div><label>Tutar (TL)</label><input type="text" id="tutar" inputmode="decimal" value="1.000" oninput="calc()"></div>
    <div><label>Hangi yılın parası?</label><select id="bas" onchange="calc()"></select><div class="chips" id="chips"></div></div>
    <div><label>Hangi yıla taşınsın?</label><select id="bit" onchange="calc()"></select></div>
  </div><p class="small">Yıl sonu (Aralık) TÜFE oranları zincirlenir; 2026 için Ocak–Kasım birikimli oranı kullanılır. Aralık 2026 verisi 4 Ocak 2027'de eklenecek.</p></section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Paranın değeri yıl yıl</h2><p class="small" id="grafikAcik"></p><div id="grafik"></div></section>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card"><h2>Yıllara göre enflasyon (TÜFE, yıl sonu)</h2><div class="scroll"><table id="tablo"></table></div></section>
  <section class="card"><h2>Alım gücü nasıl hesaplanır?</h2>
    <p>Enflasyon, aynı mal ve hizmet sepetinin fiyatının zaman içinde ne kadar arttığını ölçer. TÜİK her ay Tüketici Fiyat Endeksi'ni (TÜFE) açıklar; Aralık ayındaki yıllık değişim o yılın "yıl sonu enflasyonu"dur. Birden fazla yılın etkisi toplanmaz, <strong>zincirleme çarpılır</strong>.</p>
    <div class="rule"><strong>Bugünkü karşılık = Tutar × (1 + e₁) × (1 + e₂) × … × (1 + eₙ)</strong> &nbsp;·&nbsp; eᵢ: aradaki her yılın enflasyonu</div>
    <p>Örneğin 2021'de %36,08, 2022'de %64,27 enflasyon olduysa iki yılın toplam etkisi %100,35 değil, 1,3608 × 1,6427 − 1 = <strong>%123,5</strong>'tir.</p>
    <h3>Yıllık ortalama enflasyon</h3><p>Dönemin toplam artışının yıllık bileşik karşılığıdır: (1 + toplam artış)<sup>1/yıl</sup> − 1. "Son 10 yılda paramız yılda ortalama yüzde kaç eridi" sorusunun cevabı budur.</p>
    <h3>Alım gücü kaybı</h3><p>Geçmişteki 1.000 TL bugün 1.000 TL olarak duruyorsa, bugünkü değeri 1.000 ÷ (1 + toplam artış)'tır; aradaki fark alım gücü kaybıdır. Maaş artışınızı değerlendirirken zam oranını aynı dönemin enflasyonuyla değil, bileşik toplamıyla karşılaştırın.</p>
  </section>
"""

script = """
// Yıl sonu TÜFE (%). 2026: Ocak–Kasım birikimli (Aralık verisi 4 Ocak 2027'de eklenecek)
const ENF = {2000:39.0,2001:68.5,2002:29.7,2003:18.4,2004:9.3,2005:7.72,2006:9.65,2007:8.39,2008:10.06,2009:6.53,2010:6.4,2011:10.45,2012:6.16,2013:7.4,2014:8.17,2015:8.81,2016:8.53,2017:11.92,2018:20.3,2019:11.84,2020:14.6,2021:36.08,2022:64.27,2023:64.77,2024:44.38,2025:30.89,2026:28.94};
const SON = 2026, SON_ETIKET = 'Kasım 2026';
const yillar = Object.keys(ENF).map(Number);
const etiket = y => y === SON ? SON_ETIKET : 'Aralık ' + y;
// "yıl Y parası" = Aralık Y fiyat düzeyi; Y0 → Y1 çarpanı: (Y0, Y1] yıllarının enflasyonu
function carpan(y0, y1){ let k = 1; const a = Math.min(y0,y1), b = Math.max(y0,y1); for (let y = a+1; y <= b; y++) k *= 1 + ENF[y]/100; return y1 >= y0 ? k : 1/k; }
const pct = x => '%' + x.toLocaleString('tr-TR', {minimumFractionDigits: 2, maximumFractionDigits: 2});

const selBas = document.getElementById('bas'), selBit = document.getElementById('bit');
const opts = [1999, ...yillar].map(y => `<option value="${y}">${y === 1999 ? 'Aralık 1999' : etiket(y)}</option>`).join('');
selBas.innerHTML = opts; selBit.innerHTML = opts; selBas.value = 2015; selBit.value = SON;
document.getElementById('chips').innerHTML = [2005,2010,2015,2020,2023].map(y => `<button onclick="selBas.value=${y};calc()">${y}</button>`).join('');

function calc(){
  const tutar = parseTR(document.getElementById('tutar').value), y0 = +selBas.value, y1 = +selBit.value;
  if (!tutar) return;
  const k = carpan(y0, y1), sonuc = tutar * k, yil = Math.abs(y1 - y0) || 1;
  const toplam = Math.max(k, 1/k) - 1, ort = Math.pow(Math.max(k, 1/k), 1/yil) - 1;
  const steps = [];
  const a = Math.min(y0,y1), b = Math.max(y0,y1), zincir = [];
  for (let y = a+1; y <= b; y++) zincir.push(`${y}: ${pct(ENF[y])}`);
  if (y1 > y0){
    steps.push(`${etiket(y0)} ile ${etiket(y1)} arasındaki yıllık enflasyonlar: ${zincir.join(', ')}.`);
    steps.push(`Zincirleme çarpan: ${zincir.map(z=>'(1 + '+z.split(': ')[1]+')').join(' × ')} = <strong>${k.toLocaleString('tr-TR',{maximumFractionDigits:4})}</strong> → toplam artış <strong>${pct(toplam*100)}</strong>.`);
    steps.push(`${fmt(tutar)} TL × ${k.toLocaleString('tr-TR',{maximumFractionDigits:4})} = <strong>${fmt(sonuc)} TL</strong>. Yani ${y0} yılında ${fmt(tutar)} TL ile alınan sepet için ${etiket(y1)}'${sonek(etiket(y1),'de')} ${fmt(sonuc)} TL gerekir.`);
    steps.push(`Yıllık ortalama (bileşik) enflasyon: ${k.toLocaleString('tr-TR',{maximumFractionDigits:4})}<sup>1/${yil}</sup> − 1 = <strong>${pct(ort*100)}</strong>. Elde tutulan ${fmt(tutar)} TL'nin alım gücü bu dönemde ${pct((1-1/k)*100)} eridi; bugün ${fmt(tutar/k)} TL'lik ${y0} parasına denk.`);
  } else if (y1 < y0){
    steps.push(`${etiket(y1)} ile ${etiket(y0)} arasındaki yıllık enflasyonlar: ${zincir.join(', ')}; çarpan ${(1/k).toLocaleString('tr-TR',{maximumFractionDigits:4})}.`);
    steps.push(`${fmt(tutar)} TL ÷ ${(1/k).toLocaleString('tr-TR',{maximumFractionDigits:4})} = <strong>${fmt(sonuc)} TL</strong>: bugünkü ${fmt(tutar)} TL, ${etiket(y1)} fiyatlarıyla ${fmt(sonuc)} TL'ye karşılık gelir.`);
  } else steps.push('Aynı yıl seçildi; değişim yok.');
  document.getElementById('result').innerHTML = `<div class="hero"><div class="k">${etiket(y0)} parasıyla ${fmt(tutar)} TL, ${etiket(y1)} itibarıyla</div><div class="v">${fmt(sonuc)} TL</div><div class="s">Toplam enflasyon ${pct(toplam*100)} · yıllık ortalama ${pct(ort*100)} · ${yil} yıl</div></div>` +
    `<div class="result"><div class="tile"><div class="k">Çarpan</div><div class="v">${k.toLocaleString('tr-TR',{maximumFractionDigits:2})}×</div></div><div class="tile"><div class="k">Alım gücü kaybı</div><div class="v">${y1>y0 ? pct((1-1/k)*100) : '—'}</div></div><div class="tile"><div class="k">${fmt(tutar)} TL'nin bugünkü alım gücü</div><div class="v">${y1>y0 ? fmt(tutar/k)+' TL' : '—'}</div></div><div class="tile"><div class="k">Yıl sayısı</div><div class="v">${yil}</div></div></div>` + waBtn();
  document.getElementById('steps').innerHTML = steps.map(s=>`<li>${s}</li>`).join('');
  grafik(tutar, Math.min(y0,y1), Math.max(y0,y1));
  document.getElementById('tablo').innerHTML = `<thead><tr><th>Yıl</th><th class=n>Yıl sonu TÜFE</th><th class=n>Yıl başındaki ${fmt(tutar)} TL yıl sonunda</th></tr></thead><tbody>` + yillar.slice().reverse().map(y => `<tr${y>Math.min(y0,y1)&&y<=Math.max(y0,y1)?' class="hl"':''}><td>${y}${y===SON?' (Ocak–Kasım)':''}</td><td class=n>${pct(ENF[y])}</td><td class=n>${fmt(tutar*(1+ENF[y]/100))}</td></tr>`).join('') + '</tbody>';
}

function grafik(tutar, a, b){
  // a yılındaki tutarın her yıl sonundaki nominal karşılığı (çizgi) + alım gücü (ikinci çizgi)
  const pts = []; let k = 1; pts.push({y:a, v:tutar, g:tutar});
  for (let y = a+1; y <= b; y++){ k *= 1 + ENF[y]/100; pts.push({y, v: tutar*k, g: tutar/k}); }
  const W = 860, H = 300, L = 70, R = 20, T = 20, B = 40;
  const maxV = Math.max(...pts.map(p=>p.v)), minG = Math.min(...pts.map(p=>p.g));
  const x = i => L + (W-L-R) * (pts.length===1 ? 0.5 : i/(pts.length-1));
  const yv = v => T + (H-T-B) * (1 - v/maxV);
  const path = pts.map((p,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${yv(p.v).toFixed(1)}`).join(' ');
  const path2 = pts.map((p,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${yv(p.g).toFixed(1)}`).join(' ');
  const ticks = [0, .25, .5, .75, 1].map(f => { const v = maxV*f; return `<line x1="${L}" x2="${W-R}" y1="${yv(v)}" y2="${yv(v)}" stroke="var(--line)"/><text x="${L-6}" y="${yv(v)+4}" text-anchor="end" font-size="11" fill="var(--muted)">${fmt0(v)}</text>`; }).join('');
  const step = Math.ceil(pts.length/10);
  const labels = pts.map((p,i)=> i%step===0 || i===pts.length-1 ? `<text x="${x(i)}" y="${H-B+16}" text-anchor="middle" font-size="11" fill="var(--muted)">${p.y}</text>` : '').join('');
  const dots = pts.map((p,i)=> i===pts.length-1 ? `<circle cx="${x(i)}" cy="${yv(p.v)}" r="4" fill="var(--accent)"/><text x="${x(i)-8}" y="${yv(p.v)-10}" text-anchor="end" font-size="12" font-weight="700" fill="var(--accent)">${fmt0(p.v)} TL</text><circle cx="${x(i)}" cy="${yv(p.g)}" r="4" fill="var(--ok)"/><text x="${x(i)-8}" y="${yv(p.g)+16}" text-anchor="end" font-size="12" font-weight="700" fill="var(--ok)">${fmt0(p.g)} TL</text>` : '').join('');
  document.getElementById('grafik').innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto" role="img" aria-label="Paranın değeri grafiği">${ticks}<path d="${path}" fill="none" stroke="var(--accent)" stroke-width="2.5"/><path d="${path2}" fill="none" stroke="var(--ok)" stroke-width="2.5" stroke-dasharray="6 4"/>${dots}${labels}</svg>`;
  document.getElementById('grafikAcik').innerHTML = `<span style="color:var(--accent)">■</span> ${a} yılındaki ${fmt0(tutar)} TL'lik sepetin her yıl sonundaki fiyatı &nbsp; <span style="color:var(--ok)">■</span> aynı ${fmt0(tutar)} TL elde tutulsaydı ${a} fiyatlarıyla alım gücü`;
}
(function(){ const t = parseFloat(new URLSearchParams(location.search).get('tutar')); if (t > 0) document.getElementById('tutar').value = t.toLocaleString('tr-TR'); })();
document.getElementById('tutar').addEventListener('blur', e => { const v = parseTR(e.target.value); if (v) e.target.value = v.toLocaleString('tr-TR'); });
calc();
"""

faq = [
 ("2015'teki 1.000 TL bugün kaç TL eder?", "Aralık 2015'ten Kasım 2026'ya yıl sonu TÜFE oranları zincirlendiğinde yaklaşık 18 kat: 1.000 TL bugün 18.000 TL civarına karşılık gelir. Kesin tutar yukarıdaki araçta."),
 ("Toplam enflasyon neden yıllık oranların toplamından büyük?", "Her yılın enflasyonu bir önceki yılın fiyat düzeyi üzerine biner; oranlar toplanmaz, çarpılır. 2022 ve 2023'teki iki %64'lük yıl toplamda %128 değil, %170 artış demektir."),
 ("Yıl sonu enflasyonu ile yıllık ortalama arasındaki fark nedir?", "Yıl sonu, Aralık ayını bir önceki Aralık'la karşılaştırır. Yıllık ortalama ise 12 ayın ortalama endeksini önceki 12 ayın ortalamasıyla karşılaştırır; kira artışında bu ikincisi kullanılır. Bu araç yıl sonu oranlarını kullanır."),
 ("Maaşım enflasyon kadar arttı mı?", "Başlangıç yılını ve o zamanki maaşınızı girin; çıkan tutar bugün aynı alım gücü için gereken maaştır. Bugünkü maaşınız bundan düşükse reel olarak kaybettiniz demektir."),
 ("Veriler nereden geliyor?", "TÜİK Tüketici Fiyat Endeksi bültenleri; 2000–2025 Aralık yıllık değişimleri ve 2026 Ocak–Kasım birikimli değişimi. Her ayın 3'ünde güncellenir."),
]

html = iskelet("Paranın Alım Gücü Hesaplama: Geçmişteki Para Bugün Kaç TL? (2000–2026)",
 "2015'teki 1.000 TL bugün kaç TL? TÜİK yıl sonu TÜFE oranlarıyla iki yıl arasındaki toplam enflasyon, yıllık ortalama, alım gücü kaybı ve grafik. 2000–2026 yıllık enflasyon tablosu.",
 "TÜİK TÜFE · 2000–2026", "Geçmişteki para bugün kaç TL eder?",
 "Bir tutar ve iki yıl seçin; aradaki toplam enflasyonu, yıllık ortalamasını, alım gücü kaybını ve yıl yıl grafiğini görün.", govde, script, faq)
pathlib.Path("enflasyon-hesaplama.html").write_text(html, encoding="utf-8"); print("yazıldı")
