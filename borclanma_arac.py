"""Askerlik ve doğum borçlanması aracı → borclanma-hesaplama.html
Oranlar: 5510 m.41 (7566 s.K. ile 1.1.2026'dan beri doğum %32, diğerleri %45). Tutarlar donem.py'deki asgari ücretten gelir.
Değişiklikten sonra: python3 borclanma_arac.py && ./yayinla.sh "..." """
from ortak import iskelet
from sayfalar import fmt, fmt0
import donem, pathlib

G26, G27 = donem.ASG_2026_BRUT / 30, donem.ASG_2027_BRUT / 30
def tutar(gun, oran, g): return donem.k(gun * g * oran)
def tablo(satir, oran):
    return ('<div class="scroll dar"><table><thead><tr><th>Süre</th><th class="n">2026</th><th class="n">2027</th><th class="n">Fark</th></tr></thead><tbody>' + "".join(
        f'<tr><td>{ad}</td><td class="n">{fmt0(tutar(g, oran, G26))}</td><td class="n">{fmt0(tutar(g, oran, G27))}</td><td class="n">+{fmt0(tutar(g, oran, G27) - tutar(g, oran, G26))}</td></tr>' for ad, g in satir) + "</tbody></table></div>")
ASKER = [("6 ay (180 gün)", 180), ("8 ay (240 gün)", 240), ("12 ay (360 gün)", 360), ("15 ay (450 gün)", 450), ("18 ay (540 gün)", 540), ("20 ay (600 gün)", 600)]
DOGUM = [("1 yıl (360 gün)", 360), ("1 çocuk (720 gün)", 720), ("2 çocuk (1.440 gün)", 1440), ("3 çocuk (2.160 gün)", 2160)]
A26, A27, D26, D27 = (fmt(donem.k(g * o)) for g, o in ((G26, .45), (G27, .45), (G26, .32), (G27, .32)))

govde = f"""
  <style>.dar th,.dar td{{padding:8px 5px;font-size:.92rem}} .chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}} .chips button{{border:1px solid var(--line);background:var(--card);color:var(--text);border-radius:999px;padding:6px 11px;font-size:.88rem;cursor:pointer;font-family:inherit}} .err{{color:#c0392b;font-size:.85rem;min-height:1.1em;margin-top:4px}}</style>
  <section class="card"><div class="grid">
    <div><label for="tur">Borçlanma türü</label><select id="tur" onchange="turDegis()"><option value="askerlik">Askerlik (%45)</option><option value="dogum">Doğum (%32)</option><option value="diger">Diğer (%45)</option></select></div>
    <div><label for="gun">Borçlanılacak gün</label><input type="text" id="gun" inputmode="numeric" value="540" oninput="calc()"><div class="chips" id="chips"></div><div class="err" id="gun-err"></div></div>
    <div><label for="kazanc">Hangi kazançtan?</label><select id="kazanc" onchange="calc()"><option value="asgari">En düşük tutar</option><option value="ozel">Kendi kazancım</option></select></div>
    <div id="brutKutu" class="hide"><label for="brut">Aylık brüt kazanç (TL)</label><input type="text" id="brut" inputmode="decimal" value="60.000" oninput="calc()"><div class="small" id="brutNot"></div></div>
  </div>
  <h3>Giriş tarihiniz değişir mi? <span class="small">(isteğe bağlı)</span></h3>
  <div class="grid">
    <div><label for="giris">İlk sigorta giriş tarihi</label><input type="text" id="giris" class="tarih" inputmode="numeric" placeholder="GG.AA.YYYY" oninput="mask(this);calc()"><div class="err" id="giris-err"></div></div>
    <div><label for="once" id="onceEtiket">Askerlik ilk sigortadan önce mi?</label><select id="once" onchange="calc()"><option value="evet">Evet, önce</option><option value="hayir">Hayır, sonra</option></select></div>
    <div><label for="dilim">Vergi indirimi (ücretli çalışansanız)</label><select id="dilim" onchange="calc()"><option value="0">Hesaba katma</option><option value="0.15">%15 dilimindeyim</option><option value="0.20">%20 dilimindeyim</option><option value="0.27">%27 dilimindeyim</option><option value="0.35">%35 dilimindeyim</option><option value="0.40">%40 dilimindeyim</option></select></div>
  </div></section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card"><h2>Askerlik borçlanması tutarları (en düşük kazançtan, TL)</h2>
{tablo(ASKER, .45)}
    <p class="small">Günlük en az 2026'da {A26} TL, 2027'de {A27} TL. Tutarı başvuru tarihi belirler: 2026'da başvuranlar 2026, 1 Ocak 2027 ve sonrasında başvuranlar 2027 tutarını öder.</p></section>
  <section class="card"><h2>Doğum borçlanması tutarları (en düşük kazançtan, TL)</h2>
{tablo(DOGUM, .32)}
    <p class="small">Günlük en az 2026'da {D26} TL, 2027'de {D27} TL. Her çocuk için en fazla 720 gün, toplam en fazla 3 çocuk.</p></section>
  <section class="card"><h2>Borçlanma nasıl hesaplanır?</h2>
    <div class="rule"><strong>Borçlanma bedeli = Gün sayısı × seçilen günlük kazanç × oran</strong><br>Oran doğumda %32, askerlikte ve diğer borçlanmalarda %45'tir (5510 sayılı Kanun m. 41; 7566 sayılı Kanunla 1 Ocak 2026'dan beri).</div>
    <p>Günlük kazancı siz seçersiniz: en az asgari ücret, en çok asgari ücretin 9 katı. Çoğu kişi en düşük tutarı seçer. Daha yüksek kazanç seçmek ileride bağlanacak aylığı artırabilir; en düşük kazançtan borçlanmak ise ortalama kazancınız yüksekse aylığı bir miktar düşürebilir.</p>
    <h3>Askerlik borçlanması</h3>
    <p>Er veya erbaş olarak silah altında ya da yedek subay okulunda geçen süreler borçlanılır. Bedelli askerlikte yalnızca fiilen askerde geçen günler sayılır. Aynı günlerde adınıza prim ödenmişse o günler borçlanılamaz.</p>
    <h3>Doğum borçlanması</h3>
    <p>Doğumdan önce sigorta kaydınız olmalıdır (staj veya çıraklık kaydı da olabilir). Doğumdan sonraki 2 yılda çalışmadığınız günler borçlanılır; çocuğun bu sürede yaşıyor olması gerekir. En fazla 3 çocuk için, çocuk başına 720 güne kadar.</p>
    <h3>Giriş tarihi ne zaman geriye gider?</h3>
    <p>Borçlanılan süre <strong>ilk sigorta girişinden önceyse</strong> giriş tarihi, borçlanılan gün kadar geriye çekilir. Askerliğini işe girmeden yapanlarda durum budur. Doğum borçlanmasında ise kural olarak giriş tarihi değişmez; staj veya çıraklık kaydından sonra, ilk sigorta girişinden önce doğum yapanlar istisnadır.</p>
    <p>Örnek: ilk girişi 1 Mart 2000 olan ve askerliğini daha önce yapan biri 540 gün borçlanırsa başlangıcı 1 Eylül 1998'e gider ve <strong>EYT kapsamına</strong> girer; 60 yaş şartı kalkar. 25 yıl sigortalılık (kadında 20) ve prim günü şartları ise sürer.</p>
    <h3>Ne zaman gerek yok?</h3>
    <p>Prim gününüz zaten yetiyorsa ve giriş tarihiniz değişmiyorsa borçlanma emekliliği öne çekmez. Önce <a href="/ne-zaman-emekli-olurum/">Ne zaman emekli olurum?</a> aracında eksik gününüzü kontrol edin.</p>
    <h3>Başvuru ve ödeme</h3>
    <p>Başvuru e-Devlet üzerinden veya sosyal güvenlik merkezinden yapılır. SGK borcu size tebliğ eder; ödeme süresi tebliğden itibaren <strong>1 aydır</strong>, taksit yoktur. Bir kısmını öderseniz yalnızca o kadar gün sayılır. Hiç ödemezseniz başvuru geçersiz olur ve yeniden başvurmanız gerekir; yeni başvuru, o günün tutarından hesaplanır.</p>
  </section>
  <p class="small">Kaynaklar: 5510 sayılı Kanun m. 41 ve 82, 7566 sayılı Kanun, SGK borçlanma sayfası, Gelir İdaresi Başkanlığı 25.07.2024 tarihli özelgesi. Bilgilendirme amaçlıdır; kesin gün, tutar ve giriş tarihini SGK belirler. Son güncelleme: 31.12.2026.</p>
"""

script = """
const ASG26 = __ASG26__, ASG27 = DONEM.asg27, YENI = !!ASG27 && Date.now() >= DONEM.gecis;
const ORAN = {askerlik: .45, dogum: .32, diger: .45}, UST = {askerlik: 1440, dogum: 2160, diger: 3600};
const AD = {askerlik: 'Askerlik borçlanması', dogum: 'Doğum borçlanması', diger: 'Borçlanma'};
const CIP = {askerlik: [['6 ay',180],['12 ay',360],['15 ay',450],['18 ay',540],['20 ay',600]], dogum: [['1 yıl',360],['1 çocuk',720],['2 çocuk',1440],['3 çocuk',2160]], diger: [['3 ay',90],['6 ay',180],['1 yıl',360],['2 yıl',720]]};
const ONCE = {askerlik: 'Askerlik ilk sigortadan önce mi?', dogum: 'Doğum, staj kaydından sonra ama ilk sigortadan önce mi?', diger: 'Bu süre ilk sigortadan önce mi?'};
const $ = id => document.getElementById(id), r2 = x => Math.round(x * 100 + 1e-6) / 100;
const fmtD = x => x.toLocaleDateString('tr-TR', {day: '2-digit', month: 'long', year: 'numeric'});
const kisa = x => String(x.getDate()).padStart(2,'0') + '.' + String(x.getMonth()+1).padStart(2,'0') + '.' + x.getFullYear();

function mask(el){ const raw = el.value.replace(/\\D/g,'').slice(0,8); el.value = raw.length>4 ? raw.slice(0,2)+'.'+raw.slice(2,4)+'.'+raw.slice(4) : raw.length>2 ? raw.slice(0,2)+'.'+raw.slice(2) : raw; }
function okuTarih(){ // {t} ya da {hata}
  const raw = $('giris').value.replace(/\\D/g,''), g = +raw.slice(0,2), a = +raw.slice(2,4), y = +raw.slice(4);
  if (!raw) return {};
  if (raw.length >= 2 && (g < 1 || g > 31)) return {hata: 'Gün 1 ile 31 arasında olmalı.'};
  if (raw.length >= 4 && (a < 1 || a > 12)) return {hata: 'Ay 1 ile 12 arasında olmalı.'};
  if (raw.length < 8) return {hata: 'Tarihi gün, ay, yıl olarak 8 rakamla girin.'};
  const t = new Date(y, a-1, g);
  if (t.getMonth() !== a-1 || t.getDate() !== g) return {hata: 'Böyle bir tarih yok (örn. 31 Şubat).'};
  if (y < 1950) return {hata: "Yıl 1950'den küçük olamaz."};
  if (t.getTime() > Date.now()) return {hata: 'Giriş tarihi bugünden ileri olamaz.'};
  return {t};
}
// SGK hesabı: 1 ay 30 gün, 1 yıl 360 gün
function geri(t, gun){
  const n = t.getFullYear()*360 + t.getMonth()*30 + Math.min(30, t.getDate()) - 1 - gun, y = Math.floor(n/360), a = Math.floor((n%360)/30), g = n%30 + 1;
  return new Date(y, a, Math.min(g, new Date(y, a+1, 0).getDate()));
}
const GRUP = ['8 Eylül 1999 ve öncesi (EYT, yaş şartı yok)', '9 Eylül 1999 – 30 Nisan 2008 (kadın 58, erkek 60 yaş)', '1 Mayıs 2008 ve sonrası (7.200 gün, kademeli yaş)'];
const grup = t => t <= new Date(1999,8,8) ? 0 : t <= new Date(2008,3,30) ? 1 : 2;

function turDegis(){
  const tur = $('tur').value;
  $('gun').value = {askerlik: '540', dogum: '720', diger: '360'}[tur]; $('once').value = tur === 'dogum' ? 'hayir' : 'evet';
  hazirla(); calc();
}
function hazirla(){ const tur = $('tur').value; $('onceEtiket').textContent = ONCE[tur];
  $('chips').innerHTML = CIP[tur].map(([a, g]) => `<button type="button" onclick="$('gun').value='${g}';calc()">${a}</button>`).join(''); }

function calc(){
  const tur = $('tur').value, oran = ORAN[tur], ozel = $('kazanc').value === 'ozel'; let gun = Math.floor(parseTR($('gun').value));
  $('brutKutu').classList.toggle('hide', !ozel);
  $('gun-err').textContent = !gun ? 'Gün sayısını yazın.' : gun > UST[tur] ? (tur === 'dogum' ? 'Doğum borçlanması en fazla 2.160 gündür (3 çocuk).' : `En fazla ${fmt0(UST[tur])} gün hesaplanır.`) : '';
  gun = Math.min(gun || 0, UST[tur]);
  const brut = parseTR($('brut').value), gunluk = asg => ozel ? Math.min(asg*9, Math.max(asg, brut)) / 30 : asg / 30, bedel = asg => r2(gun * gunluk(asg) * oran);
  const simdi = YENI ? ASG27 : ASG26, yil = YENI ? 2027 : 2026, B = bedel(simdi), S = !YENI && ASG27 ? bedel(ASG27) : null;
  $('brutNot').textContent = !ozel ? '' : brut < simdi ? `En az ${fmt0(simdi)} TL (asgari ücret) alınır.` : brut > simdi*9 ? `En çok ${fmt0(simdi*9)} TL (asgari ücretin 9 katı) alınır.` : '';
  const steps = [], tiles = [], notlar = [];
  steps.push(`Günlük kazanç: ${ozel ? 'aylık ' + fmt(gunluk(simdi)*30) : yil + ' brüt asgari ücreti ' + fmt(simdi)} TL ÷ 30 = <strong>${fmt(gunluk(simdi))} TL</strong>.`);
  steps.push(`Günlük borçlanma bedeli: ${fmt(gunluk(simdi))} × %${Math.round(oran*100)} = <strong>${fmt(r2(gunluk(simdi)*oran))} TL</strong>.`);
  steps.push(`Toplam: ${fmt0(gun)} gün × ${fmt(gunluk(simdi))} × %${Math.round(oran*100)} = <strong>${fmt(B)} TL</strong>. Prim gününüze ${fmt0(gun)} gün eklenir.`);
  tiles.push(['Günlük bedel', fmt(r2(gunluk(simdi)*oran)) + ' TL'], ['Eklenen prim günü', fmt0(gun) + ' gün']);
  if (S !== null){
    steps.push(`1 Ocak 2027'den sonra başvurursanız günlük kazanç ${fmt(gunluk(ASG27))} TL olur; aynı gün için bedel <strong>${fmt(S)} TL</strong>, yani ${fmt(r2(S-B))} TL fazla.`);
    tiles.push(['1 Ocak 2027 sonrası', fmt(S) + ' TL'], ['Beklemenin maliyeti', '+' + fmt(r2(S-B)) + ' TL']);
  }
  const dilim = +$('dilim').value;
  if (dilim){ const v = r2(B*dilim); tiles.push(['Tahmini vergi indirimi', fmt(v) + ' TL']);
    steps.push(`Ücretli çalışıyorsanız ödediğiniz bedel gelir vergisi matrahınızdan düşülür: ${fmt(B)} × %${Math.round(dilim*100)} ≈ <strong>${fmt(v)} TL</strong> daha az vergi. Ödeme belgesini işvereninize verin; indirim ödeme ayından başlayarak ücretinize yayılır, dilim değişirse tutar da değişir.`); }
  const o = okuTarih(); $('giris-err').textContent = o.hata || ''; let link = '';
  if (o.t && gun){
    if ($('once').value === 'evet'){
      const y = geri(o.t, gun), g0 = grup(o.t), g1 = grup(y);
      tiles.push(['Yeni sigorta başlangıcı', fmtD(y)]);
      steps.push(`Borçlanılan süre ilk girişten önce olduğu için sigorta başlangıcı ${fmt0(gun)} gün geriye gider (1 yıl 360 gün sayılır): ${fmtD(o.t)} → <strong>${fmtD(y)}</strong>.`);
      steps.push(g0 === g1 ? `Emeklilik grubunuz değişmiyor: ${GRUP[g0]}. Yine de prim gününüz artar ve sigortalılık süreniz öne çekilir.` : `Emeklilik grubunuz değişiyor: ${GRUP[g0]} → <strong>${GRUP[g1]}</strong>.`);
      if (g0 !== g1) notlar.push(`<strong>Emeklilik grubunuz değişiyor.</strong> Yeni başlangıç ${fmtD(y)}: ${GRUP[g1]}. Sigortalılık süresi ve prim günü şartları ayrıca aranır.`);
      link = `/ne-zaman-emekli-olurum/?giris=${kisa(y)}&cinsiyet=${tur === 'dogum' ? 'K' : 'E'}`;
    } else {
      steps.push('Borçlanılan süre ilk girişten sonra olduğu için giriş tarihiniz değişmez; yalnızca prim gününüz artar.');
      link = `/ne-zaman-emekli-olurum/?giris=${kisa(o.t)}&cinsiyet=${tur === 'dogum' ? 'K' : 'E'}`;
    }
  }
  $('result').innerHTML = `<div class="hero"><div class="k">${AD[tur]} · ${fmt0(gun)} gün · ${YENI ? '2027 tutarı' : "31 Aralık 2026'ya kadar başvurursanız"}</div><div class="v">${fmt(B)} TL</div><div class="s">${S !== null ? `1 Ocak 2027'den sonra ${fmt(S)} TL (${fmt(r2(S-B))} TL fazla)` : `Günlük ${fmt(r2(gunluk(simdi)*oran))} TL`}</div></div>` +
    `<div class="result">${tiles.map(([k, v]) => `<div class="tile"><div class="k">${k}</div><div class="v">${v}</div></div>`).join('')}</div>` +
    notlar.map(n => `<div class="note">${n}</div>`).join('') + (link ? `<p><a href="${link}">Bu giriş tarihiyle ne zaman emekli olurum?</a></p>` : '') + waBtn();
  $('steps').innerHTML = steps.map(s => `<li>${s}</li>`).join('');
}
$('brut').addEventListener('blur', e => { const v = parseTR(e.target.value); if (v) e.target.value = v.toLocaleString('tr-TR'); });
(function(){ const q = new URLSearchParams(location.search);
  if (ORAN[q.get('tur')]) { $('tur').value = q.get('tur'); if (q.get('tur') === 'dogum'){ $('gun').value = '720'; $('once').value = 'hayir'; } }
  if (+q.get('gun') > 0) $('gun').value = String(Math.floor(+q.get('gun')));
  if (/^\\d{2}\\.\\d{2}\\.\\d{4}$/.test(q.get('giris') || '')) $('giris').value = q.get('giris'); })();
hazirla(); calc();
""".replace("__ASG26__", str(donem.ASG_2026_BRUT))

faq = [
 ("18 ay askerlik borçlanması ne kadar?", f"18 ay 540 gündür. En düşük tutardan 2026'da {fmt(tutar(540, .45, G26))} TL, 1 Ocak 2027'den sonraki başvurularda {fmt(tutar(540, .45, G27))} TL'dir."),
 ("1 çocuk için doğum borçlanması ne kadar?", f"En fazla 720 gün için en düşük tutardan 2026'da {fmt(tutar(720, .32, G26))} TL, 1 Ocak 2027'den sonraki başvurularda {fmt(tutar(720, .32, G27))} TL'dir. Daha az gün de borçlanabilirsiniz."),
 ("2026'da başvurdum, 2027'de ödersem hangi tutar geçerli?", "2026 tutarı. Bedeli başvuru tarihi belirler; ödeme, SGK'nın borcu tebliğ etmesinden itibaren 1 ay içinde yapılır ve 2027'ye sarkabilir. 1 Ocak 2027 ve sonrasındaki başvurularda 2027 tutarı geçerlidir."),
 ("Askerliğin tamamını borçlanmak zorunda mıyım?", "Hayır. İhtiyacınız kadar gün borçlanabilirsiniz. Giriş tarihiniz de borçlandığınız gün kadar geriye gider."),
 ("Askerlik borçlanması EYT kazandırır mı?", "Askerliğinizi ilk sigortadan önce yaptıysanız ve borçlanılan gün kadar geriye gidince başlangıcınız 8 Eylül 1999 veya öncesine düşüyorsa evet. Sonra yaptıysanız yalnızca prim gününüz artar."),
 ("Doğum borçlanması giriş tarihini geri çeker mi?", "Kural olarak hayır, yalnızca prim günü ekler. İstisna: doğum, staj veya çıraklık kaydından sonra ama ilk sigorta girişinden önceyse başlangıç geriye gidebilir."),
 ("Borçlanma bedelini vergiden düşebilir miyim?", "Ücretli çalışıyorsanız evet. Gelir İdaresi, askerlik ve doğum borçlanması primlerinin ödendiği aydan başlayarak ücretin gelir vergisi matrahından indirilebileceğini belirtiyor. Ödeme belgesini işvereninize verin."),
 ("Taksitle ödeyebilir miyim?", "Hayır. Borç 1 ay içinde ödenir. Bir kısmını öderseniz yalnızca ödediğiniz kadar gün sayılır."),
]
html = iskelet("Askerlik ve Doğum Borçlanması Hesaplama 2026–2027",
 f"Askerlik borçlanması 18 ay: 2026'da {fmt0(tutar(540, .45, G26))} TL, 2027'de {fmt0(tutar(540, .45, G27))} TL. Doğum borçlanması, giriş tarihinin geriye gidip gitmediği ve EYT etkisi adım adım.",
 "5510 sayılı Kanun m. 41", "Askerlik ve doğum borçlanması ne kadar tutar?",
 "Gün sayısını yazın; 2026 ve 2027 tutarını, beklemenin maliyetini ve sigorta giriş tarihinizin geriye gidip gitmediğini görün.", govde, script, faq)
pathlib.Path("borclanma-hesaplama.html").write_text(html, encoding="utf-8"); print("yazıldı")
