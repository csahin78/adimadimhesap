"""MTV (motorlu taşıtlar vergisi) aracı → mtv-hesaplama.html
2026 tutarları: MTV Genel Tebliği Seri No 58 (31.12.2025 RG 33124, 5. mükerrer). 2027: 2026 tutarı × (1 + ORAN), kuruş atılır (197 s.K. m.10).

2027 kesinleşince: ORAN_2027'yi (Cumhurbaşkanı kararı varsa oradaki orana göre) düzelt, KESIN_2027'ye kaynağı yaz, sonra
python3 mtv_arac.py && ./yayinla.sh "2027 MTV kesinleşti"   (tebliğdeki birkaç satırı mutlaka karşılaştır)
Yeni yıl: TARIFE'yi yeni tebliğle değiştir, YIL'ı artır, ESIK'e yeni yılı ekle."""
import json, pathlib
from ortak import iskelet
from ekler import sonek
from sayfalar import fmt0

YIL = 2027
ORAN_2027 = 2783          # on binde: %27,83 (24.11.2026 RG yeniden değerleme oranı)
KESIN_2027 = "59 Seri No.lu MTV Genel Tebliği (31 Aralık 2026 tarihli ve 33477 sayılı Resmî Gazete, 5. mükerrer)"
SON_GUN = ["1 Şubat", "2 Ağustos"]   # 31.01.2027 pazar, 31.07.2027 cumartesi → izleyen ilk iş günü
ORAN_YAZI = "%" + f"{ORAN_2027/100:.2f}".replace(".", ",")
TAHMIN = "" if KESIN_2027 else " (tahmini)"

# (I) sayılı tarife: 1.1.2018 ve sonrasında ilk tescil. Motor hacmi grubu → değer dilimi satırları → [1–3, 4–6, 7–11, 12–15, 16+ yaş]
OTO = [
 [[5750, 4010, 2238, 1689, 593], [6319, 4409, 2459, 1861, 655], [6902, 4807, 2693, 2032, 706]],
 [[10016, 7510, 4354, 3077, 1181], [11023, 8264, 4794, 3375, 1290], [12028, 9012, 5220, 3685, 1408]],
 [[19472, 15226, 8948, 5458, 2113], [21251, 16600, 9775, 5964, 2307]],
 [[30679, 23625, 13886, 8264, 3248], [33474, 25784, 15147, 9012, 3547]],
 [[46027, 33413, 20874, 12465, 4930], [50217, 36448, 22768, 13606, 5378]],
 [[64175, 55837, 34878, 18758, 6875], [70018, 60905, 38053, 20466, 7503]],
 [[97744, 87954, 52976, 26443, 9684], [106641, 95940, 57791, 28839, 10578]],
 [[153684, 132712, 78152, 34878, 13886], [167671, 144770, 85271, 38053, 15147]],
 [[251554, 188627, 111714, 50206, 19472], [274415, 205781, 121873, 54769, 21251]],
]
# (I/A) sayılı tarife: 31.12.2017 ve öncesinde ilk tescil (değer dilimi yok)
ESKI = [[5750, 4010, 2238, 1689, 593], [10016, 7510, 4354, 3077, 1181], [17705, 13829, 8145, 4957, 1917], [27898, 21478, 12624, 7510, 2958], [41840, 30372, 18977, 11333, 4479],
        [58347, 50754, 31704, 17044, 6255], [88859, 79955, 48158, 24031, 8813], [139721, 120647, 71048, 31704, 12624], [228681, 171485, 101555, 45632, 17705]]
MOTO = [[1069, 799, 589, 362, 136], [2214, 1676, 1069, 589, 362], [5719, 3398, 1676, 1069, 589], [13876, 9167, 5719, 4540, 2214]]
# (II) sayılı tarife: [1–6, 7–15, 16+ yaş]
MINIBUS = [[6875, 4540, 2214]]
PANEL = [[9167, 5719, 3398], [13876, 9167, 5719]]
KAMYON = [[6163, 4094, 2004], [12488, 7234, 4094], [18763, 15616, 6163], [20831, 17690, 8292], [25036, 20831, 12488], [31315, 25036, 14548]]

HACIM = ["1.300 cm³ ve altı", "1.301–1.600 cm³", "1.601–1.800 cm³", "1.801–2.000 cm³", "2.001–2.500 cm³", "2.501–3.000 cm³", "3.001–3.500 cm³", "3.501–4.000 cm³", "4.001 cm³ ve üzeri"]
KW = ["70 kW ve altı", "71–85 kW", "86–105 kW", "106–120 kW", "121–150 kW", "151–180 kW", "181–210 kW", "211–240 kW", "241 kW ve üzeri"]
YAS5, YAS3 = ["1–3 yaş", "4–6 yaş", "7–11 yaş", "12–15 yaş", "16 yaş ve üzeri"], ["1–6 yaş", "7–15 yaş", "16 yaş ve üzeri"]

# Taşıt değeri sınırları, ilk tescil yılına göre: (≤1600 alt, ≤1600 üst, 1601–2000, 2001–2500, 2501–3500, 3501–4000, 4001+)
ESIK = {
 2018: [40000, 70000, 100000, 125000, 250000, 400000, 475000],
 2019: [46300, 81100, 115900, 144800, 289700, 463600, 550500],
 2020: [51800, 90800, 129800, 162100, 324400, 519200, 616500],
 2021: [56500, 99000, 141600, 176800, 353900, 566400, 672600],
 2022: [70600, 123700, 177000, 221000, 442300, 708000, 840700],
 2023: [114000, 199700, 285800, 356900, 714300, 1143400, 1357700],
 2024: [180600, 316400, 452800, 565500, 1131800, 1811800, 2151400],
 2025: [259900, 455300, 651700, 813900, 1628900, 2607700, 3096500],
 2026: [309100, 541500, 775100, 968100, 1937500, 3101800, 3683200],
}
ESIK[2027] = [x * (10000 + ORAN_2027) // 10000 // 100 * 100 for x in ESIK[2026]]   # yüz liranın altı atılır
SUTUN = [None, None, 2, 2, 3, 4, 4, 5, 6]                                          # motor grubu → ESIK sütunu

def zamli(x): return x * (10000 + ORAN_2027) // 10000                               # bir liranın altı atılır
def donustur(t): return [donustur(x) if isinstance(x, list) else zamli(x) for x in t]
T26 = {"oto": OTO, "eski": ESKI, "moto": MOTO, "minibus": MINIBUS, "panel": PANEL, "kamyon": KAMYON}
T27 = {k: donustur(v) for k, v in T26.items()}
O7 = T27["oto"]

def satirlar(tarife, adlar, basliklar, bol=1, sutun=5):   # birim başlıkta yazar
    """Tarife tablosu; değer dilimi olanlarda her dilim ayrı satır."""
    r = ""
    for ad, g in zip(adlar, tarife):
        dilim = isinstance(g[0], list)
        for i, s in enumerate(g if dilim else [g]):
            etiket = {3: ["en düşük", "orta", "en yüksek"], 2: ["düşük", "yüksek"]}[len(g)][i] if dilim else None
            r += f"<tr><td>{ad.replace(' cm³', '').replace(' kW', '')}</td>" + (f"<td>{etiket}</td>" if dilim else "") + "".join(f'<td class="n">{fmt0(x // bol)}</td>' for x in s[:sutun]) + "</tr>"
    dilimli = isinstance(tarife[0][0], list)
    return ('<div class="scroll dar"><table><thead><tr><th>' + basliklar[0] + "</th>" + ("<th>Değer dilimi</th>" if dilimli else "") + "".join(f'<th class="n">{b}</th>' for b in basliklar[1:]) + f"</tr></thead><tbody>{r}</tbody></table></div>")

K5 = ["1–3 yaş", "4–6 yaş", "7–11 yaş", "12–15 yaş", "16+ yaş"]; K3 = ["1–6 yaş", "7–15 yaş", "16+ yaş"]
esik_tablo = ('<div class="scroll dar"><table><thead><tr><th>İlk tescil</th><th class="n">1.600 cm³\'e kadar</th><th class="n">1.601–2.000</th><th class="n">2.001–2.500</th><th class="n">2.501–3.500</th><th class="n">3.501–4.000</th><th class="n">4.001+</th></tr></thead><tbody>' +
    "".join(f'<tr><td>{y}{TAHMIN if y == YIL else ""}</td><td class="n">{fmt0(e[0])} / {fmt0(e[1])}</td>' + "".join(f'<td class="n">{fmt0(x)}</td>' for x in e[2:]) + "</tr>" for y, e in sorted(ESIK.items(), reverse=True)) + "</tbody></table></div>")
oran_cumle = (f"2027 tutarları {KESIN_2027} ile kesinleşti; artış {ORAN_YAZI}." if KESIN_2027 else
    f"2027 tutarları, 24 Kasım 2026'da Resmî Gazete'de ilan edilen {ORAN_YAZI} yeniden değerleme oranıyla hesaplandı. Cumhurbaşkanı farklı bir oran belirleyebilir; 2026 için ilan edilen %25,49 yerine %18,95 uygulanmıştı. Karar çıkarsa bu sayfa güncellenir.")

govde = f"""
  <style>.dar th,.dar td{{padding:8px 6px;font-size:.9rem}} .dar td{{white-space:nowrap}} #yasTablo td{{white-space:normal}} .err{{color:#c0392b;font-size:.85rem;min-height:1.1em;margin-top:4px}} #yaslar tr.simdi td{{font-weight:700;color:var(--accent)}}</style>
  <section class="card"><div class="grid">
    <div><label for="tur">Araç türü</label><select id="tur" onchange="turDegis()"><option value="otomobil">Otomobil, SUV (hibrit dahil)</option><option value="elektrikli">Elektrikli otomobil</option><option value="motosiklet">Motosiklet</option><option value="panelvan">Panelvan, motorlu karavan</option><option value="minibus">Minibüs</option><option value="kamyonet">Kamyonet, kamyon, çekici</option></select></div>
    <div id="hacimKutu"><label for="hacim" id="hacimEt">Motor hacmi</label><select id="hacim" data-liste onchange="hacimDegis()"></select></div>
    <div><label for="model">Model yılı</label><input type="text" id="model" inputmode="numeric" maxlength="4" value="2021" oninput="modelDegis()"><div class="err" id="model-err"></div></div>
    <div id="tescilKutu"><label for="tescil">Türkiye'de ilk tescil yılı</label><select id="tescil" data-liste onchange="elle=true;degerDoldur();calc()"></select></div>
    <div id="degerKutu"><label for="deger">İlk tescildeki değeri (KDV hariç)</label><select id="deger" data-liste onchange="calc()"></select></div>
  </div>
  <p class="small" id="degerNot">Değer, faturadaki KDV hariç (ÖTV dahil) tutardır; bugünkü fiyat veya kasko değeri değildir. KDV dahil fiyatı biliyorsanız 1,20{"'" + sonek("1,20", "e")} bölün (10 Temmuz 2023'ten önceki alımlarda 1,18{"'" + sonek("1,18", "e")}). Dilim ilk tescilde belirlenir, sonraki yıllarda değişmez.</p>
  </section>
  <section class="card" id="result"></section>
  <div class="ad">reklam alanı</div>
  <section class="card"><h2>Adım adım hesap</h2><ol class="steps" id="steps"></ol></section>
  <section class="card" id="yaslar"><h2>Verginiz hangi yıl düşer?</h2><div class="scroll dar"><table id="yasTablo"></table></div>
    <p class="small">Yaş ilerledikçe araç daha ucuz sütuna geçer. Tutarlar {YIL} tarifesiyledir; her yılbaşındaki zam ayrıca eklenir.</p></section>
  <section class="card"><h2>{YIL} MTV tablosu{TAHMIN}: 2018 ve sonrasında tescil edilen otomobiller (TL)</h2>
{satirlar(O7, HACIM, ["Motor (cm³)"] + K5)}
    <p class="small">{oran_cumle}</p></section>
  <section class="card"><h2>Değer dilimi sınırları (TL, KDV hariç)</h2>
    <p>Aracınızın ilk tescil yılındaki satıra bakın. Değeri sınırı aşmıyorsa düşük, aşıyorsa yüksek dilimdedir. 1.600 cm³'e kadar iki sınır, yani üç dilim vardır.</p>
{esik_tablo}</section>
  <section class="card"><h2>{YIL} MTV tablosu{TAHMIN}: 2017 ve öncesinde tescil edilen otomobiller (TL)</h2>
{satirlar(T27["eski"], HACIM, ["Motor (cm³)"] + K5)}
    <p class="small">Bu araçlarda taşıt değeri dikkate alınmaz.</p></section>
  <section class="card"><h2>{YIL} elektrikli otomobil MTV tablosu{TAHMIN} (TL)</h2>
{satirlar(O7, KW, ["Motor (kW)"] + K5[:3], 4, 3)}
    <p class="small">Yalnız elektrik motoru olan araçlar, motor gücüne karşılık gelen satırdaki verginin %25'ini öder. Hibritler motor hacmine göre tam vergi öder.</p></section>
  <section class="card"><h2>{YIL} motosiklet MTV tablosu{TAHMIN} (TL)</h2>
{satirlar(T27["moto"], ["100–250 cm³", "251–650 cm³", "651–1.200 cm³", "1.201 cm³ ve üzeri"], ["Motor (cm³)"] + K5)}</section>
  <section class="card"><h2>{YIL} minibüs, panelvan ve kamyonet MTV tablosu{TAHMIN} (TL)</h2>
{satirlar(T27["minibus"] + T27["panel"] + T27["kamyon"][:2], ["Minibüs", "Panelvan, 1.900 cm³ ve altı", "Panelvan, 1.901 cm³ ve üzeri", "Kamyonet, 1.500 kg'a kadar", "Kamyonet, 1.501–3.500 kg"], ["Araç"] + K3)}
    <p class="small">Aracınızın hangi gruba girdiğini ruhsattaki "cinsi" satırı belirler. Kamyonette azami toplam ağırlığa bakılır.</p></section>
  <section class="card"><h2>MTV nasıl hesaplanır?</h2>
    <div class="rule"><strong>Araç yaşı = {YIL} − model yılı + 1</strong><br>Tarifede motor hacmi, değer dilimi ve yaşın kesiştiği tutar yıllık vergidir.</div>
    <h3>Hangi tarife?</h3>
    <p>İlk tescili 1 Ocak 2018 ve sonrasında olan otomobiller motor hacmi, değer ve yaşa göre; 31 Aralık 2017 ve öncesinde olanlar yalnızca motor hacmi ve yaşa göre vergilenir. İkinci el alınca tarife ve değer dilimi değişmez.</p>
    <h3>Ne zaman ödenir?</h3>
    <p>Yıllık vergi Ocak ve Temmuz aylarında iki eşit taksitle ödenir. 2027'de 31 Ocak pazar, 31 Temmuz cumartesi olduğu için son günler <strong>{SON_GUN[0]} {YIL}</strong> ve <strong>{SON_GUN[1]} {YIL}</strong> pazartesidir. Ödeme Dijital Vergi Dairesi'nden, bankalardan veya vergi dairesinden yapılır.</p>
    <h3>Yıl içinde alınan sıfır araç</h3>
    <p>İlk altı ayda tescil edilen araç yılın tamamı için, 1 Temmuz ve sonrasında tescil edilen araç yalnızca ikinci taksit için vergi öder.</p>
    <h3>Kasko değerinin %5'i</h3>
    <p>Kanun, yıllık vergi aracın ocak ayında ilan edilen kasko değerinin %5'ini aşıyorsa bir alt satırdaki tutarın ödenmesine imkân tanır. Daha çok yüksek motorlu eski araçlarda görülür; uygulanıp uygulanmadığını vergi dairenizden öğrenin.</p>
  </section>
  <p class="small">Kaynaklar: 197 sayılı Motorlu Taşıtlar Vergisi Kanunu, MTV Genel Tebliği Seri No: 51–59, 24 Kasım 2026 tarihli Resmî Gazete (yeniden değerleme oranı). Bilgilendirme amaçlıdır; borcunuzu Dijital Vergi Dairesi'nden kontrol edin. Son güncelleme: 31.12.2026.</p>
"""

script = """
const MTV = __MTV__;
const $ = id => document.getElementById(id), YIL = MTV.yil, AZ = Math.floor;
const AD = {otomobil: 'Otomobil', elektrikli: 'Elektrikli otomobil', motosiklet: 'Motosiklet', panelvan: 'Panelvan', minibus: 'Minibüs', kamyonet: 'Kamyonet'};
const SECENEK = {otomobil: MTV.hacim, elektrikli: MTV.kw, motosiklet: ['100–250 cm³', '251–650 cm³', '651–1.200 cm³', '1.201 cm³ ve üzeri'], panelvan: ['1.900 cm³ ve altı', '1.901 cm³ ve üzeri'], minibus: [''], kamyonet: ["1.500 kg'a kadar", '1.501–3.500 kg', '3.501–5.000 kg', '5.001–10.000 kg', '10.001–20.000 kg', '20.001 kg ve üzeri']};
const ETIKET = {otomobil: 'Motor hacmi', elektrikli: 'Motor gücü', motosiklet: 'Motor hacmi', panelvan: 'Motor hacmi', minibus: '', kamyonet: 'Azami toplam ağırlık'};
const ANAHTAR = {motosiklet: 'moto', panelvan: 'panel', minibus: 'minibus', kamyonet: 'kamyon'};
const BAS5 = [1, 4, 7, 12, 16], BAS3 = [1, 7, 16];
let elle = false;
const oto = () => $('tur').value === 'otomobil' || $('tur').value === 'elektrikli';
const doldur = (el, ops, sec) => { el.innerHTML = ops.map(([v, t]) => `<option value="${v}">${t}</option>`).join(''); el.value = ops.some(o => String(o[0]) === String(sec)) ? String(sec) : String(ops[0][0]); };
const ek = (n, tur) => n + "'" + sonek(n, tur);
const para = n => (n % 1 ? fmt(n) : fmt0(n)) + ' TL';

function hacimDoldur(sec){ const t = $('tur').value; $('hacimEt').textContent = ETIKET[t]; doldur($('hacim'), SECENEK[t].map((x, i) => [i, x]), sec); $('hacimKutu').classList.toggle('hide', t === 'minibus'); }
// 0 = 2017 ve öncesi
function tescilDoldur(sec){ const o = []; for (let y = YIL; y >= 2018; y--) o.push([y, y]); o.push([0, '2017 ve öncesi']); doldur($('tescil'), o, sec); }
function sinirlar(){ const e = MTV.esik[$('tescil').value], h = +$('hacim').value; return e ? (h < 2 ? [e[0], e[1]] : [e[MTV.sutun[h]]]) : []; }
function dilimAdlari(){ const s = sinirlar(); return s.length === 2 ? [`${fmt0(s[0])} TL'yi aşmayan`, `${fmt0(s[0])} TL'yi aşan, ${fmt0(s[1])} TL'yi aşmayan`, `${fmt0(s[1])} TL'yi aşan`] : s.length ? [`${fmt0(s[0])} TL'yi aşmayan`, `${fmt0(s[0])} TL'yi aşan`] : []; }
// En üst dilim varsayılır: 2018 sonrası araçların çoğu oradadır
function degerDoldur(sec){ const a = dilimAdlari(), g = oto() && a.length > 0; $('tescilKutu').classList.toggle('hide', !oto()); $('degerKutu').classList.toggle('hide', !g); $('degerNot').classList.toggle('hide', !g);
  if (g) doldur($('deger'), a.map((x, i) => [i, x]), sec === undefined ? a.length - 1 : sec); }
function modelOku(){ const raw = $('model').value.trim(), m = /^\\d{4}$/.test(raw) ? +raw : 0;
  if (!m) return {hata: 'Model yılını 4 rakamla yazın.'};
  if (m > YIL) return {hata: `Model yılı en fazla ${YIL} olabilir.`};
  return m < 1950 ? {hata: "Model yılı 1950'den küçük olamaz."} : {m}; }
// dilim sayısı aynıysa kullanıcının seçtiği dilim korunur
function hacimDegis(){ degerDoldur($('deger').options.length === dilimAdlari().length ? $('deger').value : undefined); calc(); }
function turDegis(){ hacimDoldur($('tur').value === 'elektrikli' ? 5 : $('tur').value === 'otomobil' ? 1 : 0); degerDoldur(); calc(); }
function modelDegis(){ const o = modelOku(); if (o.m && !elle){ const eski = $('tescil').value; tescilDoldur(o.m >= 2018 ? o.m : 0); if ($('tescil').value !== eski) degerDoldur(); } calc(); }

function calc(){
  const tur = $('tur').value, h = +$('hacim').value, o = modelOku(), T = +$('tescil').value; let hata = o.hata || '';
  if (!hata && oto() && (T === 0 ? o.m > 2018 : T < o.m - 1)) hata = 'İlk tescil yılı, model yılından önce olamaz.';
  $('model-err').textContent = hata; $('yaslar').classList.toggle('hide', !!hata);
  const elek = tur === 'elektrikli', bas = oto() || tur === 'motosiklet' ? BAS5 : BAS3, yasAd = bas === BAS5 ? MTV.yas5 : MTV.yas3;
  const etiket = AD[tur] + (tur === 'minibus' ? '' : ' · ' + SECENEK[tur][h]);
  if (hata){ $('result').innerHTML = `<div class="hero"><div class="k">${YIL} MTV · ${etiket}</div><div class="v">—</div><div class="s">${hata}</div></div>`; $('steps').innerHTML = ''; return; }
  const satir = t => { const x = oto() ? (T ? t.oto[h][+$('deger').value] : t.eski[h]) : t[ANAHTAR[tur]][h]; return elek ? x.map(v => AZ(v / 4)) : x; };
  const kol = y => { let i = 0; bas.forEach((b, j) => { if (y >= b) i = j; }); return i; };
  const yas = Math.max(1, YIL - o.m + 1), k = kol(yas), S = satir(MTV.t27), V = S[k];
  const onceki = oto() ? T < YIL : o.m < YIL, yas0 = Math.max(1, YIL - o.m), k0 = kol(yas0), V0 = onceki ? satir(MTV.t26)[k0] : null;
  const tiles = [[`Ocak taksiti (son gün ${MTV.son[0]})`, para(V / 2)], [`Temmuz taksiti (son gün ${MTV.son[1]})`, para(V / 2)], ['Yaş grubu', yasAd[k]]], notlar = [], steps = [];
  if (V0 !== null){ const f = V - V0; tiles.push([`${YIL - 1} vergisi`, para(V0)], [`${ek(YIL - 1, 'e')} göre`, (f < 0 ? '−' : '+') + para(Math.abs(f))]);
    if (k !== k0) notlar.push(`<strong>Aracınız ${ek(YIL, 'de')} ${yasAd[k]} grubuna geçiyor.</strong> ` + (f < 0 ? `Tarife zamlansa da verginiz ${para(-f)} düşüyor.` : `Bu geçiş zammın bir bölümünü karşılıyor.`)); }
  const son = k + 1 < bas.length ? o.m + bas[k+1] - 1 : 0;
  if (son) tiles.push(['Sonraki düşüş', `${ek(son, 'de')} ${para(S[k+1])}`]);
  if (!MTV.kesin) notlar.push(`Tutar tahminidir: ${MTV.oran} yeniden değerleme oranına göre hesaplandı. Cumhurbaşkanı farklı bir oran belirlerse değişir.`);

  steps.push(`Araç yaşı: ${YIL} − ${o.m} + 1 = <strong>${yas}</strong>. Yaş grubu: ${yasAd[k]}.`);
  if (oto()) steps.push(T ? `İlk tescil ${T}: (I) sayılı tarife. ${T} yılı sınırlarına göre değer dilimi: ${dilimAdlari()[+$('deger').value]}. Bu dilim aracın ömrü boyunca değişmez.` : 'İlk tescil 2017 veya öncesi: (I/A) sayılı tarife. Taşıt değeri dikkate alınmaz.');
  else steps.push(tur === 'motosiklet' ? 'Motosikletler (I) sayılı tarifede motor hacmi ve yaşa göre vergilenir.' : `${AD[tur]} (II) sayılı tarifededir; yaş grupları 1–6, 7–15 ve 16 yaş üzeridir.`);
  const ham = t => { const x = oto() ? (T ? t.oto[h][+$('deger').value] : t.eski[h]) : t[ANAHTAR[tur]][h]; return x[k]; };
  steps.push(`${etiket}, ${yasAd[k]} için ${YIL - 1} tarifesi ${para(ham(MTV.t26))}. ${MTV.kesin ? YIL + ' tarifesi' : MTV.oran + ' artışla'}: ${fmt0(ham(MTV.t26))} × ${MTV.carpan} = <strong>${para(ham(MTV.t27))}</strong> (kuruş atılır).`);
  if (elek) steps.push(`Yalnız elektrikli olduğu için bu tutarın %25'i alınır: ${fmt0(ham(MTV.t27))} × %25 = <strong>${para(V)}</strong>.`);
  steps.push(`İki eşit taksit: Ocak ve Temmuz'da <strong>${para(V / 2)}</strong>.`);
  if (oto() && T && dilimAdlari().length){ const t = MTV.t27.oto[h].map(x => elek ? AZ(x[k] / 4) : x[k]); steps.push('Dilimden emin değilseniz: ' + t.map((x, i) => `${dilimAdlari()[i]} için ${para(x)}`).join('; ') + '.'); }

  $('result').innerHTML = `<div class="hero"><div class="k">${YIL} MTV${MTV.kesin ? '' : ' (tahmini)'} · ${etiket} · ${yas} yaşında</div><div class="v">${para(V)}</div><div class="s">Yıllık toplam; Ocak ve Temmuz'da ${para(V / 2)}</div></div>` +
    `<div class="result">${tiles.map(([a, b]) => `<div class="tile"><div class="k">${a}</div><div class="v">${b}</div></div>`).join('')}</div>` + notlar.map(n => `<div class="note">${n}</div>`).join('') + waBtn();
  $('steps').innerHTML = steps.map(s => `<li>${s}</li>`).join('');
  $('yasTablo').innerHTML = '<thead><tr><th>Yıllar</th><th>Yaş grubu</th><th class="n">Yıllık vergi</th></tr></thead><tbody>' + bas.map((b, i) => { if (i < k) return ''; const a = Math.max(YIL, o.m + b - 1), z = i + 1 < bas.length ? o.m + bas[i+1] - 2 : 0;
    return `<tr class="${i === k ? 'simdi' : ''}"><td>${z ? (a === z ? a : a + '–' + z) : a + ' ve sonrası'}</td><td>${yasAd[i]}</td><td class="n">${para(S[i])}</td></tr>`; }).join('') + '</tbody>';
}
(function(){ const q = new URLSearchParams(location.search);
  if (AD[q.get('tur')]) $('tur').value = q.get('tur');
  hacimDoldur(q.get('hacim') !== null ? q.get('hacim') : $('tur').value === 'elektrikli' ? 5 : $('tur').value === 'otomobil' ? 1 : 0);
  if (/^\\d{4}$/.test(q.get('model') || '')) $('model').value = q.get('model');
  const m = modelOku().m || YIL; elle = /^(0|20\\d\\d)$/.test(q.get('tescil') || ''); tescilDoldur(elle ? q.get('tescil') : m >= 2018 ? m : 0);
  degerDoldur(q.get('deger') !== null ? q.get('deger') : undefined); })();
calc();
""".replace("__MTV__", json.dumps({"yil": YIL, "kesin": bool(KESIN_2027), "oran": ORAN_YAZI, "carpan": f"{1 + ORAN_2027/10000:.4f}".replace(".", ","), "t26": T26, "t27": T27, "esik": ESIK, "sutun": SUTUN,
                                 "hacim": HACIM, "kw": KW, "son": SON_GUN, "yas5": YAS5, "yas3": YAS3}, ensure_ascii=False, separators=(",", ":")))

e160 = [O7[5][i][0] // 4 for i in (0, 1)]
faq = [
 ("2027 MTV zammı yüzde kaç?", (f"{ORAN_YAZI}. Yeniden değerleme oranı bu yıl indirim yapılmadan uygulandı (2026'da %25,49 yerine %18,95 uygulanmıştı). Tutarlar {KESIN_2027} ile yayımlandı." if KESIN_2027 else f"Kanuna göre artış, yeniden değerleme oranı olan {ORAN_YAZI}. Cumhurbaşkanı 31 Aralık'a kadar farklı bir oran belirleyebilir; 2026 için %25,49 yerine %18,95 uygulanmıştı. Karar çıkmazsa {ORAN_YAZI} geçerli olur.")),
 ("1.6 motor aracın 2027 MTV'si ne kadar?", f"1.301–1.600 cm³ arası, 2018 ve sonrasında tescil edilen otomobilde 1–3 yaşta {fmt0(O7[1][0][0])}–{fmt0(O7[1][2][0])} TL, 4–6 yaşta {fmt0(O7[1][0][1])}–{fmt0(O7[1][2][1])} TL, 7–11 yaşta {fmt0(O7[1][0][2])}–{fmt0(O7[1][2][2])} TL. Tutar, aracın ilk tescildeki değerine göre değişir."),
 ("1.3 motor ve altı araçta 2027 MTV ne kadar?", f"1–3 yaşta {fmt0(O7[0][0][0])}–{fmt0(O7[0][2][0])} TL, 4–6 yaşta {fmt0(O7[0][0][1])}–{fmt0(O7[0][2][1])} TL, 7–11 yaşta {fmt0(O7[0][0][2])}–{fmt0(O7[0][2][2])} TL."),
 ("Elektrikli otomobil MTV öder mi?", f"Evet, motor gücüne karşılık gelen tutarın %25'ini öder. 160 kW gücündeki 1–3 yaş bir otomobil (örneğin arkadan itişli Togg T10X) 2027'de değer dilimine göre {fmt0(e160[0])} veya {fmt0(e160[1])} TL öder."),
 ("Taşıt değeri kasko değeri mi?", "Hayır. Aracın ilk tescilindeki KDV hariç, ÖTV dahil fatura değeridir. İkinci el fiyatı veya kasko değeri dilimi değiştirmez."),
 ("Araç yaşı nasıl hesaplanır?", f"Model yılı esas alınır: {YIL} − model yılı + 1. 2025 model araç {YIL}{chr(39)}{sonek(YIL, 'de')} 3 yaşındadır. Trafiğe çıktığı ay önemli değildir."),
 ("MTV borcu olan araç satılır mı?", "Hayır. Devir için o tarihe kadar vadesi gelmiş MTV borcunun ödenmiş olması gerekir. Geciken taksite her ay için gecikme zammı eklenir."),
 ("Neden bazı yerlerde 6.179 TL yazıyor?", f"O rakam 2025 tarifesine (4.834 TL) {ORAN_YAZI} eklenerek bulunmuş. 2026'da en düşük otomobil vergisi 5.750 TL'ye çıktığı için 2027 karşılığı {fmt0(O7[0][0][0])} TL'dir."),
]
html = iskelet(f"MTV Hesaplama {YIL}: Araba Vergisi Ne Kadar?",
 f"{YIL} MTV{TAHMIN}: 1.3 motor 1–3 yaş {fmt0(O7[0][0][0])} TL'den, 1.6 motor {fmt0(O7[1][0][0])} TL'den başlıyor. Yaşa ve motora göre yıllık vergi, taksitler ve verginizin düşeceği yıl.",
 "197 sayılı MTV Kanunu", f"{YIL} MTV hesaplama: araba vergim ne kadar?",
 f"Model yılını ve motor hacmini seçin; {YIL} ve {YIL - 1} vergisini, Ocak ve Temmuz taksitini ve verginizin hangi yıl düşeceğini görün.", govde, script, faq)

if __name__ == "__main__":
    pathlib.Path("mtv-hesaplama.html").write_text(html, encoding="utf-8"); print("yazıldı")
