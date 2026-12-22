"""Yıllık izin, fazla mesai ve işsizlik maaşı araçlarını ortak iskeletle üretir."""
from ortak import iskelet
import pathlib

# ---------------- 1. Yıllık izin ----------------
yillik_izin = iskelet(
 "Kaç Gün Yıllık İznim Var? Yıllık İzin Hesaplama 2026",
 "Kıdeminize ve yaşınıza göre yıllık ücretli izin hakkınız, kullanılmayan izin ücreti ve kesintileri. 4857 sayılı İş Kanunu 53. maddeye göre adım adım.",
 "4857 s. İş Kanunu m. 53–59", "Kaç gün yıllık iznim var?",
 "İşe giriş tarihinizi ve yaşınızı yazın; bu yıl hak ettiğiniz izin gününü, bugüne kadar biriken toplam hakkı ve kullanılmayan izinlerin ücretini görün.",
 """
  <section class="card"><div class="grid">
    <div><label>İşe giriş tarihi <span class="small">(gün ay yıl)</span></label><input type="text" id="giris" inputmode="numeric" placeholder="GG.AA.YYYY" value="15.03.2018" maxlength="10" oninput="mask(this);calc()"><div class="err" id="giris-err"></div></div>
    <div><label>Yaşınız</label><input type="text" id="yas" inputmode="numeric" value="35" oninput="calc()"></div>
    <div><label>Bugüne kadar kullandığınız toplam izin (gün)</label><input type="text" id="kullanilan" inputmode="numeric" value="40" oninput="calc()"></div>
    <div><label>Aylık brüt ücret (TL) <span class="small">izin ücreti için</span></label><input type="text" id="brut" inputmode="decimal" value="50.000" oninput="calc()"></div>
    <div><label>Çalışma yeri</label><select id="yeralti" onchange="calc()"><option value="0">Normal</option><option value="4">Yer altı maden işi (+4 gün)</option></select></div>
  </div></section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card"><h2>Yıllık izin nasıl hesaplanır?</h2>
    <p>Yıllık ücretli izne hak kazanmak için aynı işverende <strong>en az bir yıl</strong> çalışmış olmak gerekir. İzin, her hizmet yılının dolmasıyla doğar ve süresi kıdeme göre artar:</p>
    <div class="scroll"><table><thead><tr><th>Kıdem</th><th class=n>Yıllık izin</th></tr></thead><tbody>
      <tr><td>1 yıldan 5 yıla kadar (5 yıl dahil)</td><td class=n>14 gün</td></tr>
      <tr><td>5 yıldan fazla, 15 yıldan az</td><td class=n>20 gün</td></tr>
      <tr><td>15 yıl ve daha fazla</td><td class=n>26 gün</td></tr>
      <tr><td>18 yaşından küçük veya 50 yaşından büyük işçiler</td><td class=n>en az 20 gün</td></tr>
      <tr><td>Yer altı maden işçileri</td><td class=n>+4 gün</td></tr></tbody></table></div>
    <div class="rule"><strong>İzin günleri iş günüdür:</strong> hafta tatili ve resmî tatiller izin süresinden sayılmaz. 14 günlük izin, takvimde yaklaşık 2,5 haftaya karşılık gelir.</div>
    <h3>"5 yıl dahil" ne demek?</h3><p>5. hizmet yılını dolduran işçi 6. yıla girerken 20 güne hak kazanır. Örneğin 15 Mart 2018'de işe giren biri 15 Mart 2023'te 5. yılı doldurur; bu tarihte hak ettiği izin (5. yılın izni) 14 gündür, 15 Mart 2024'te hak edeceği 6. yıl izni 20 gündür.</p>
    <h3>Kullanılmayan izin ücreti</h3><p>İş sözleşmesi sona erdiğinde kullanılmayan izin günlerinin ücreti, son <strong>çıplak brüt ücret</strong> üzerinden ödenir (yemek, yol gibi ekler dahil edilmez). Bu ücretten SGK primi, gelir vergisi ve damga vergisi kesilir. Çalışırken izin yerine para alınamaz; izin hakkı ancak fesihte ücrete dönüşür ve 5 yıllık zamanaşımına tabidir.</p>
  </section>
 """,
 """
function mask(el){ const raw = el.value.replace(/\\D/g,'').slice(0,8); el.value = raw.length>4 ? raw.slice(0,2)+'.'+raw.slice(2,4)+'.'+raw.slice(4) : raw.length>2 ? raw.slice(0,2)+'.'+raw.slice(2) : raw; }
function okuTarih(id){ const raw = document.getElementById(id).value.replace(/\\D/g,''); if (raw.length!==8) return null; const g=+raw.slice(0,2), a=+raw.slice(2,4), y=+raw.slice(4); const t=new Date(y,a-1,g); return (t.getFullYear()===y&&t.getMonth()===a-1&&t.getDate()===g)?t:null; }
const fmtD = x => x.toLocaleDateString('tr-TR', {day:'2-digit', month:'long', year:'numeric'});
function izinGun(yil, yas, ek){ let g = yil <= 5 ? 14 : yil < 15 ? 20 : 26; if (yas < 18 || yas > 50) g = Math.max(g, 20); return g + ek; }
function calc(){
  const giris = okuTarih('giris'); const err = document.getElementById('giris-err');
  if (!giris){ err.textContent = document.getElementById('giris').value ? 'Tarihi gün, ay, yıl olarak 8 rakamla girin.' : ''; return; }
  const today = new Date(); today.setHours(0,0,0,0);
  if (giris > today){ err.textContent = 'Giriş tarihi bugünden ileri olamaz.'; return; } err.textContent = '';
  const yas = parseTR(document.getElementById('yas').value) || 35, kullanilan = parseTR(document.getElementById('kullanilan').value) || 0, brut = parseTR(document.getElementById('brut').value), ek = +document.getElementById('yeralti').value;
  // dolan hizmet yılları
  let tamYil = today.getFullYear() - giris.getFullYear(); const yd = new Date(giris); yd.setFullYear(giris.getFullYear()+tamYil); if (yd > today) tamYil--;
  const steps = [], rows = []; let toplam = 0;
  for (let y = 1; y <= tamYil; y++){ const g = izinGun(y, yas, ek); toplam += g; const t = new Date(giris); t.setFullYear(giris.getFullYear()+y); rows.push({y, t, g}); }
  const sonraki = new Date(giris); sonraki.setFullYear(giris.getFullYear()+tamYil+1);
  const sonrakiGun = izinGun(tamYil+1, yas, ek);
  const kalan = Math.max(0, toplam - kullanilan);
  const gunluk = brut/30, ucret = gunluk * kalan;
  steps.push(`İşe giriş ${fmtD(giris)}; bugüne kadar dolan tam hizmet yılı: <strong>${tamYil}</strong>.`);
  if (tamYil === 0) steps.push(`Henüz bir yıl dolmadı; ilk izin hakkı ${fmtD(sonraki)} tarihinde doğar (${sonrakiGun} gün).`);
  else { steps.push(`Her dolan yıl için hak edilen izin: ${rows.map(r=>`${r.y}. yıl ${r.g}`).join(', ')} gün = toplam <strong>${toplam} gün</strong>.`); steps.push(`Kullanılan ${kullanilan} gün düşülünce birikmiş izin: <strong>${kalan} gün</strong>.`); }
  steps.push(`Bir sonraki hak ediş: ${fmtD(sonraki)} tarihinde <strong>${sonrakiGun} gün</strong>${(yas<18||yas>50)?' (yaş nedeniyle en az 20)':''}.`);
  if (brut && kalan) steps.push(`Kullanılmayan izin ücreti (fesihte): ${fmt(brut)} ÷ 30 × ${kalan} = <strong>${fmt(ucret)} TL brüt</strong>; SGK, gelir ve damga vergisi kesilir.`);
  document.getElementById('result').innerHTML = `<div class="hero"><div class="k">${tamYil ? 'Birikmiş yıllık izin hakkınız' : 'Henüz izin hakkı doğmadı'}</div><div class="v">${tamYil ? kalan + ' iş günü' : fmtD(sonraki)}</div><div class="s">${tamYil ? `Toplam hak edilen ${toplam} gün, kullanılan ${kullanilan} gün · bir sonraki hak ediş ${fmtD(sonraki)}: ${sonrakiGun} gün` : `İlk hak ediş ${sonrakiGun} gün olacak`}</div></div>` +
    `<div class="result"><div class="tile"><div class="k">Dolan hizmet yılı</div><div class="v">${tamYil}</div></div><div class="tile"><div class="k">Bu yılki izin hakkı</div><div class="v">${tamYil ? rows[rows.length-1].g : 0} gün</div></div><div class="tile"><div class="k">Toplam hak edilen</div><div class="v">${toplam} gün</div></div><div class="tile"><div class="k">Kullanılmayan izin ücreti</div><div class="v">${brut && kalan ? fmt(ucret) + ' TL' : '—'}</div></div></div>` +
    (rows.length ? `<div class="scroll" style="margin-top:14px"><table><thead><tr><th>Hizmet yılı</th><th>Hak ediş tarihi</th><th class=n>İzin günü</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${r.y}. yıl</td><td>${fmtD(r.t)}</td><td class=n>${r.g}</td></tr>`).join('')}</tbody></table></div>` : '') + waBtn();
  document.getElementById('steps').innerHTML = steps.map(s=>`<li>${s}</li>`).join('');
}
document.getElementById('brut').addEventListener('blur', e => { const v = parseTR(e.target.value); if (v) e.target.value = v.toLocaleString('tr-TR'); });
calc();
 """,
 [("1 yıl dolmadan izin alabilir miyim?", "Yasal hak bir yıl dolunca doğar; ancak işveren isterse avans izin verebilir. Bu, sonraki yılın hakkından düşülür."),
  ("İzin günlerine hafta sonu dahil mi?", "Hayır. Yıllık izin iş günü olarak sayılır; izin süresine rastlayan hafta tatili, ulusal bayram ve genel tatil günleri izinden düşülmez. 14 günlük izin kullanan işçi takvimde yaklaşık 18–20 gün işten uzak kalır."),
  ("Kullanmadığım izinler yanar mı?", "Hayır. Kullanılmayan izinler birikir, iş sözleşmesi sona erince son brüt ücret üzerinden ödenir. Fesihten itibaren 5 yıl içinde talep edilmelidir."),
  ("İzin bölünebilir mi?", "Tarafların anlaşmasıyla bölünebilir; ancak bir bölümü 10 günden az olamaz."),
  ("İşveren izin vermezse ne olur?", "İzin kullandırmamak işçiye haklı fesih hakkı verir ve idari para cezası gerektirir. Önce yazılı talep edip belgelemek, ardından Çalışma ve İş Kurumu'na (ALO 170) başvurmak izlenecek yoldur.")])

# ---------------- 2. Fazla mesai ----------------
fazla_mesai = iskelet(
 "Fazla Mesai Ücretim Ne Kadar? Fazla Mesai Hesaplama 2026",
 "Aylık brüt ücretinize göre saatlik ücret, %50 zamlı fazla çalışma, %25 zamlı fazla süreli çalışma, hafta tatili ve genel tatil çalışması ücreti; 4857 sayılı İş Kanunu 41 ve 47. maddelere göre.",
 "4857 s. İş Kanunu m. 41, 46, 47", "Fazla mesai ücretim ne kadar?",
 "Aylık brüt ücretinizi ve ay içinde yaptığınız fazla çalışma saatlerini yazın; her kalemin zamlı ücretini ve toplam brüt mesai ücretini görün.",
 """
  <section class="card"><div class="grid">
    <div><label>Aylık brüt ücret (TL)</label><input type="text" id="brut" inputmode="decimal" value="50.000" oninput="calc()"></div>
    <div><label>Haftalık normal çalışma süresi (saat)</label><input type="text" id="haftalik" inputmode="numeric" value="45" oninput="calc()"><div class="small">Sözleşmede 45'ten az yazıyorsa 45'e kadar olan kısım %25 zamlıdır</div></div>
    <div><label>Fazla çalışma: 45 saati aşan saat</label><input type="text" id="fazla" inputmode="decimal" value="20" oninput="calc()"></div>
    <div><label>Fazla sürelerle çalışma: haftalık süre ile 45 arası saat</label><input type="text" id="fazlaSure" inputmode="decimal" value="0" oninput="calc()"></div>
    <div><label>Hafta tatilinde çalışılan gün</label><input type="text" id="haftaTatili" inputmode="numeric" value="0" oninput="calc()"></div>
    <div><label>Ulusal bayram / genel tatilde çalışılan gün</label><input type="text" id="genelTatil" inputmode="numeric" value="0" oninput="calc()"></div>
  </div></section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card"><h2>Fazla mesai ücreti nasıl hesaplanır?</h2>
    <div class="rule"><strong>Saatlik ücret = Aylık brüt ücret ÷ 225</strong> &nbsp;(30 gün × 7,5 saat)</div>
    <div class="scroll"><table><thead><tr><th>Çalışma türü</th><th>Tanım</th><th class=n>Ücret</th></tr></thead><tbody>
      <tr><td>Fazla çalışma</td><td>Haftalık 45 saati aşan çalışma</td><td class=n>saatlik ücret × 1,5</td></tr>
      <tr><td>Fazla sürelerle çalışma</td><td>Sözleşmedeki haftalık süre ile 45 saat arasındaki çalışma</td><td class=n>saatlik ücret × 1,25</td></tr>
      <tr><td>Hafta tatili çalışması</td><td>Haftalık tatil gününde çalışma</td><td class=n>günlük ücret × 2,5 (1 gün tatil ücreti zaten ödenir + 1,5 gün)</td></tr>
      <tr><td>Genel tatil çalışması</td><td>Ulusal bayram ve genel tatil günlerinde çalışma</td><td class=n>günlük ücret × 2 (1 gün tatil ücreti + 1 gün)</td></tr></tbody></table></div>
    <p>Fazla çalışma yılda <strong>270 saati</strong> geçemez ve işçinin yazılı onayı gerekir. İşçi isterse zamlı ücret yerine her fazla saat için 1,5 saat <strong>serbest zaman</strong> kullanabilir. Fazla mesai ücreti normal ücretle birlikte bordroya girer; gelir vergisi, damga vergisi ve SGK primi kesilir.</p>
    <h3>Maaşa dahil fazla mesai</h3><p>Sözleşmede "fazla mesai ücrete dahildir" yazıyorsa Yargıtay bunu yılda en çok 270 saat için geçerli sayar; 270 saati aşan çalışmalar ayrıca ödenir. Ücret asgari ücretse bu madde geçersizdir.</p>
  </section>
 """,
 """
function calc(){
  const brut = parseTR(document.getElementById('brut').value), hs = parseTR(document.getElementById('haftalik').value) || 45;
  const fazla = parseTR(document.getElementById('fazla').value), fazlaSure = parseTR(document.getElementById('fazlaSure').value);
  const ht = parseTR(document.getElementById('haftaTatili').value), gt = parseTR(document.getElementById('genelTatil').value);
  if (!brut) return;
  const saatlik = brut/225, gunluk = brut/30;
  const uF = saatlik*1.5*fazla, uS = saatlik*1.25*fazlaSure, uH = gunluk*1.5*ht, uG = gunluk*1*gt;
  const toplam = uF+uS+uH+uG;
  const steps = [`Saatlik ücret: ${fmt(brut)} ÷ 225 = <strong>${fmt(saatlik)} TL</strong>; günlük ücret: ${fmt(brut)} ÷ 30 = ${fmt(gunluk)} TL.`];
  if (fazla) steps.push(`Fazla çalışma (${fazla} saat, %50 zamlı): ${fmt(saatlik)} × 1,5 × ${fazla} = <strong>${fmt(uF)} TL</strong>.`);
  if (fazlaSure) steps.push(`Fazla sürelerle çalışma (${fazlaSure} saat, %25 zamlı): ${fmt(saatlik)} × 1,25 × ${fazlaSure} = <strong>${fmt(uS)} TL</strong>.`);
  if (ht) steps.push(`Hafta tatili çalışması (${ht} gün): tatil ücreti zaten ödendiğinden ek olarak ${fmt(gunluk)} × 1,5 × ${ht} = <strong>${fmt(uH)} TL</strong>; o gün için toplam 2,5 günlük ücret.`);
  if (gt) steps.push(`Genel tatil çalışması (${gt} gün): ek bir günlük ücret ${fmt(gunluk)} × ${gt} = <strong>${fmt(uG)} TL</strong>; o gün için toplam 2 günlük ücret.`);
  steps.push(`Toplam ek brüt ücret: <strong>${fmt(toplam)} TL</strong>. Bordroda normal ücrete eklenir; gelir vergisi, damga ve SGK kesilir (net için Maaş Hesaplama aracına brüt ${fmt(brut+toplam)} yazın).`);
  if (fazla*12 > 270) steps.push(`Uyarı: aylık ${fazla} saat yıllık ${fazla*12} saat eder; yasal sınır 270 saattir.`);
  document.getElementById('result').innerHTML = `<div class="hero"><div class="k">Bu ayki fazla mesai ücreti (brüt)</div><div class="v">${fmt(toplam)} TL</div><div class="s">Saatlik ücret ${fmt(saatlik)} TL · zamlı saat ücreti ${fmt(saatlik*1.5)} TL · brüt maaş + mesai ${fmt(brut+toplam)} TL</div></div>` +
    `<div class="result"><div class="tile"><div class="k">Fazla çalışma (%50)</div><div class="v">${fmt(uF)} TL</div></div><div class="tile"><div class="k">Fazla süreli (%25)</div><div class="v">${fmt(uS)} TL</div></div><div class="tile"><div class="k">Hafta tatili</div><div class="v">${fmt(uH)} TL</div></div><div class="tile"><div class="k">Genel tatil</div><div class="v">${fmt(uG)} TL</div></div></div>` + waBtn();
  document.getElementById('steps').innerHTML = steps.map(s=>`<li>${s}</li>`).join('');
}
document.getElementById('brut').addEventListener('blur', e => { const v = parseTR(e.target.value); if (v) e.target.value = v.toLocaleString('tr-TR'); });
calc();
 """,
 [("Saatlik ücret neden 225'e bölünerek bulunuyor?", "Aylık ücret 30 gün, günlük çalışma 7,5 saat kabul edilir: 30 × 7,5 = 225 saat. Yargıtay ve SGK uygulaması bu şekildedir; haftalık 45 saat çalışan işçi için aylık 195 saat fiilen çalışılsa da hafta tatili ücretli olduğundan 225 esas alınır."),
  ("Cumartesi çalışmak fazla mesai midir?", "Haftalık toplam 45 saati aşmıyorsa hayır. Haftada 6 gün 7,5 saat çalışan işçi 45 saati tam doldurur; cumartesi çalışması o düzende normal çalışmadır. Haftada 5 gün 9 saat çalışıp cumartesi de gelen işçi için ise cumartesi saatleri fazla çalışmadır."),
  ("Gece çalışması zamlı mı?", "Gece çalışmasının kendisi için yasal zam yoktur; ancak gece döneminde 7,5 saatten fazla çalıştırılamaz ve aşan kısım fazla çalışma sayılır. Toplu sözleşmelerde gece zammı ayrıca düzenlenebilir."),
  ("Fazla mesai ücretimi alamazsam ne yapabilirim?", "Önce yazılı talep edin; ödenmezse işçi haklı nedenle fesih yapıp kıdem tazminatına hak kazanabilir. Ödenmeyen mesailer 5 yıl geriye dönük talep edilebilir; bordro, giriş-çıkış kayıtları ve tanık delil olur."),
  ("Fazla mesai net ne kadar olur?", "Mesai ücreti vergi dilimine göre kesintiye uğrar; yüksek dilimde olanlarda yaklaşık %30–35'i kesilir. Brüt maaşınız + mesai toplamını Maaş Hesaplama aracına yazarak neti görebilirsiniz.")])

# ---------------- 3. İşsizlik maaşı ----------------
issizlik = iskelet(
 "Ne Kadar İşsizlik Maaşı Alırım? İşsizlik Maaşı Hesaplama 2026",
 "Son 4 aylık brüt ücretinize ve son 3 yıldaki prim gününüze göre aylık işsizlik ödeneği tutarı ve süresi. 2026 taban 13.212 TL, tavan 26.424 TL; şartlar ve başvuru adım adım.",
 "4447 s. Kanun · 2026", "Ne kadar işsizlik maaşı alırım?",
 "Son dört ayın brüt ücretlerini ve son üç yıldaki prim gününüzü yazın; aylık ödeneği, kaç ay alacağınızı ve toplam tutarı görün.",
 """
  <section class="card"><div class="grid">
    <div><label>Son 4 ay brüt ücret ortalaması (TL)</label><input type="text" id="brut" inputmode="decimal" value="45.000" oninput="calc()"><div class="small">Prim, ikramiye ve fazla mesai dahil prime esas kazanç</div></div>
    <div><label>Son 3 yılda ödenen prim günü</label><input type="text" id="prim" inputmode="numeric" value="900" oninput="calc()"><div class="chips"><button onclick="setPrim(600)">600</button><button onclick="setPrim(900)">900</button><button onclick="setPrim(1080)">1080</button></div></div>
    <div><label>Son 120 gün kesintisiz çalıştınız mı?</label><select id="kesintisiz" onchange="calc()"><option value="1">Evet</option><option value="0">Hayır</option></select></div>
    <div><label>İşten ayrılma şekli</label><select id="fesih" onchange="calc()">
      <option value="1">İşveren çıkardı (haklı neden yok) / sözleşme süresi bitti</option>
      <option value="1">İşçi haklı nedenle feshetti (ücret ödenmemesi vb.)</option>
      <option value="0">İstifa</option>
      <option value="0">İşveren haklı nedenle (ahlak ve iyi niyet) çıkardı</option>
      <option value="1">Emeklilik için ayrılmadı, askerlik/evlilik dışı diğer</option></select></div>
  </div></section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card"><h2>İşsizlik maaşı nasıl hesaplanır?</h2>
    <div class="rule"><strong>Günlük ödenek = Son 4 ayın günlük ortalama brüt kazancı × %40</strong> &nbsp;·&nbsp; aylık ödenek = günlük × 30 &nbsp;·&nbsp; en çok brüt asgari ücretin %80'i</div>
    <div class="scroll"><table><thead><tr><th>2026</th><th class=n>Brüt</th><th class=n>Net (damga vergisi düşülmüş)</th></tr></thead><tbody>
      <tr><td>En düşük işsizlik maaşı (asgari ücretli)</td><td class=n>13.212,00 TL</td><td class=n>13.111,72 TL</td></tr>
      <tr><td>En yüksek işsizlik maaşı (tavan)</td><td class=n>26.424,00 TL</td><td class=n>26.223,44 TL</td></tr></tbody></table></div>
    <h3>Kaç ay alınır?</h3>
    <div class="scroll"><table><thead><tr><th>Son 3 yılda prim günü</th><th class=n>Ödenek süresi</th></tr></thead><tbody>
      <tr><td>600 – 899 gün</td><td class=n>180 gün (6 ay)</td></tr><tr><td>900 – 1.079 gün</td><td class=n>240 gün (8 ay)</td></tr><tr><td>1.080 gün ve üzeri</td><td class=n>300 gün (10 ay)</td></tr></tbody></table></div>
    <h3>Şartlar</h3><p>Kendi isteği ve kusuru dışında işsiz kalmak; son 120 gün hizmet akdine tabi olmak; son 3 yılda en az 600 gün prim; fesihten itibaren <strong>30 gün içinde</strong> İŞKUR'a (e-Devlet üzerinden) başvurmak. Ödenek, başvuruyu izleyen ayın sonunda başlar ve her ayın 5'inde ödenir. Ödenek süresince GSS primi İŞKUR tarafından karşılanır.</p>
    <p>Ödenekten yalnızca damga vergisi (‰7,59) kesilir; gelir vergisi ve SGK kesintisi yoktur. Ödenek alırken sigortalı işe girilirse ödenek kesilir; kalan süre, sonraki işsizlikte kullanılabilir.</p>
  </section>
 """,
 """
const ASGARI = (typeof DONEM !== 'undefined' && DONEM.asg27 && Date.now() >= DONEM.gecis ? DONEM.asg27 : 33030), TABAN = ASGARI*0.40, TAVAN = ASGARI*0.80, DAMGA = 0.00759;
function setPrim(v){ document.getElementById('prim').value = v; calc(); }
function calc(){
  const brut = parseTR(document.getElementById('brut').value), prim = parseTR(document.getElementById('prim').value);
  const kesintisiz = document.getElementById('kesintisiz').value === '1', hak = document.getElementById('fesih').value === '1';
  if (!brut) return;
  const steps = []; let html = '';
  const sure = prim >= 1080 ? 300 : prim >= 900 ? 240 : prim >= 600 ? 180 : 0;
  if (!hak || !kesintisiz || !sure){
    const neden = !hak ? 'İstifa veya işverenin haklı nedenle feshinde işsizlik ödeneği alınamaz.' : !kesintisiz ? 'Son 120 günde hizmet akdi kesintisiz olmalıdır (rapor ve ücretsiz izin gibi bazı süreler kesinti sayılmaz).' : `Son 3 yılda en az 600 gün prim gerekir; ${fmt0(prim)} gün yetersiz.`;
    document.getElementById('result').innerHTML = `<div class="hero"><div class="k">Sonuç</div><div class="v">Bu şartlarla işsizlik ödeneği hakkı doğmuyor</div><div class="s">${neden}</div></div>` + waBtn();
    document.getElementById('steps').innerHTML = `<li>${neden}</li>`; return;
  }
  const gunluk = brut/30, odenekGunluk = gunluk*0.40; let aylik = odenekGunluk*30, not = '';
  if (aylik > TAVAN){ not = `tavan (${fmt(TAVAN)} TL) uygulandı`; aylik = TAVAN; }
  else if (aylik < TABAN){ not = `taban (${fmt(TABAN)} TL) uygulandı`; aylik = TABAN; }
  const damga = aylik*DAMGA, net = aylik - damga, ay = sure/30, toplam = net*ay;
  steps.push(`Son 4 ay ortalama brüt ${fmt(brut)} TL → günlük kazanç ${fmt(brut)} ÷ 30 = ${fmt(gunluk)} TL.`);
  steps.push(`Günlük ödenek: ${fmt(gunluk)} × %40 = ${fmt(odenekGunluk)} TL; aylık: × 30 = <strong>${fmt(odenekGunluk*30)} TL</strong>${not ? ' → ' + not : ''}.`);
  steps.push(`Damga vergisi ‰7,59: ${fmt(damga)} TL. Net aylık ödenek: <strong>${fmt(net)} TL</strong>.`);
  steps.push(`Son 3 yılda ${fmt0(prim)} gün prim → ödenek süresi <strong>${sure} gün (${ay} ay)</strong>. Toplam: ${fmt(net)} × ${ay} = <strong>${fmt(toplam)} TL</strong>.`);
  steps.push(`Fesihten itibaren 30 gün içinde e-Devlet'ten İŞKUR'a başvurun; ödeme başvuruyu izleyen ayın sonunda başlar.`);
  document.getElementById('result').innerHTML = `<div class="hero"><div class="k">Aylık net işsizlik ödeneği</div><div class="v">${fmt(net)} TL</div><div class="s">${ay} ay boyunca · toplam <strong>${fmt(toplam)} TL</strong>${not ? ' · ' + not : ''}</div></div>` +
    `<div class="result"><div class="tile"><div class="k">Brüt ödenek</div><div class="v">${fmt(aylik)} TL</div></div><div class="tile"><div class="k">Damga vergisi</div><div class="v">${fmt(damga)} TL</div></div><div class="tile"><div class="k">Süre</div><div class="v">${sure} gün</div></div><div class="tile"><div class="k">Toplam net</div><div class="v">${fmt(toplam)} TL</div></div></div>` + waBtn();
  document.getElementById('steps').innerHTML = steps.map(s=>`<li>${s}</li>`).join('');
}
document.getElementById('brut').addEventListener('blur', e => { const v = parseTR(e.target.value); if (v) e.target.value = v.toLocaleString('tr-TR'); });
calc();
 """,
 [("Asgari ücretli ne kadar işsizlik maaşı alır?", "2026'da brüt 13.212 TL, damga vergisi düşülünce net 13.111,72 TL. Bu aynı zamanda en düşük ödenektir; daha düşük hesaplanan herkese bu tutar ödenir."),
  ("İstifa edersem işsizlik maaşı alabilir miyim?", "Kural olarak hayır. Ancak ücretin ödenmemesi, mobbing, sağlık nedenleri gibi haklı nedenle fesih ederseniz ve bunu belgelerseniz alabilirsiniz; işten ayrılış kodu (ör. 24) belirleyicidir."),
  ("Kıdem tazminatı alırsam işsizlik maaşı kesilir mi?", "Hayır; ikisi ayrı haklardır ve birlikte alınır."),
  ("İşsizlik maaşı alırken çalışabilir miyim?", "Sigortalı bir işe girince ödenek kesilir; kullanılmayan süre, şartlar yeniden sağlanırsa sonraki işsizlikte kullanılabilir. Kayıt dışı çalışma tespit edilirse ödenek faiziyle geri alınır."),
  ("30 günü kaçırırsam ne olur?", "Geç başvurulan her gün ödenek süresinden düşülür; mücbir sebep yoksa hak tamamen kaybolmaz ama kısalır.")])

for name, html in [("yillik-izin-hesaplama.html", yillik_izin), ("fazla-mesai-hesaplama.html", fazla_mesai), ("issizlik-maasi-hesaplama.html", issizlik)]:
    pathlib.Path(name).write_text(html, encoding="utf-8"); print("yazıldı", name)
