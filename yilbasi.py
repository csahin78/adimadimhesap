"""Yılbaşı (Ocak 2027) gündem sayfaları: asgari ücret, memur zammı, emekli zammı, kıdem tavanı.
Rakam açıklanınca ilgili sabitleri güncelle (bkz. README takvimi)."""
from sayfalar import fmt, fmt0, pct
import donem, tefe_tufe, mtv_arac

# --- parametreler (son güncelleme 14.12.2026) ---
ASG_BRUT, ASG_NET = 33030.0, 28075.50
DURUM_TARIH = "28 Aralık 2026"   # asgari ücret tutarı donem.py içinde
TUFE = [("Temmuz", 1.78), ("Ağustos", 1.84), ("Eylül", 1.84), ("Ekim", 2.58), ("Kasım", 1.11)]
ARALIK = None              # 4 Ocak 2027'de yaz
MEMUR_ONCEKI, MEMUR_OCAK = 0.07, 0.05
KIDEM_TAVAN = 73729.87
EN_DUSUK_EMEKLI = 23552.0
SENARYO = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
BTN = 'style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none"'

def bes_aylik():
    k = 1.0
    for _, o in TUFE: k *= 1 + o / 100
    return k - 1

def alti_aylik(aralik): return (1 + bes_aylik()) * (1 + aralik / 100) - 1

def memur(e6):
    fark = max(0.0, (1 + e6) / (1 + MEMUR_ONCEKI) - 1)
    return fark, (1 + fark) * (1 + MEMUR_OCAK) - 1

def durum(metin, tarih=None):
    return f'<div class="rule" style="border-left:4px solid var(--accent)"><strong>Durum ({tarih or DURUM_TARIH}):</strong> {metin}</div>'

def tbl(head, rows):
    return '<div class="scroll"><table><thead><tr>' + "".join(f"<th{' class=n' if i else ''}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"

def faq(items):
    import json, re
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return '<section class="card"><h2>Sık sorulanlar</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</section>" + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

def gundem(aktif):
    e5 = bes_aylik(); _, m5 = memur(e5)
    a = donem.asg27()
    L = [("2027-asgari-ucret", "2027 asgari ücret", f"Açıklandı: net {fmt(a['net'])} TL" if a else "Komisyon toplanıyor; karar Aralık sonunda"),
         ("ocak-2027-memur-zammi", "Ocak 2027 memur zammı", f"Şimdilik {pct(m5*100)}; 4 Ocak'ta kesinleşir"),
         ("ocak-2027-emekli-zammi", "Ocak 2027 emekli zammı", f"SSK-Bağ-Kur şimdilik {pct(e5*100)}"),
         ("2027-kidem-tazminati-tavani", "2027 kıdem tavanı", f"En az {fmt0(KIDEM_TAVAN*(1+m5))} TL"),
         ("kira-artis-hesaplama/ocak-2027-kira-artis-orani", "Ocak 2027 kira artışı", "Oran 4 Ocak'ta açıklanır"),
         ("mtv-hesaplama", "2027 araba vergisi (MTV)", f"{'Artış' if mtv_arac.KESIN_2027 else 'Tahmini artış'} {mtv_arac.ORAN_YAZI}"),
         ("tefe-tufe-oranlari", f"{tefe_tufe.sonraki(tefe_tufe.VERI[-1][0])} TEFE-TÜFE", f"TÜFE {pct(tefe_tufe.VERI[-1][3])} · ÜFE {pct(tefe_tufe.VERI[-1][6])}")]
    kutu = "".join((f'<div class="g-kutu on"><strong>{a}</strong><span>{n}</span></div>' if s == aktif else
                    f'<a class="g-kutu" href="/{s}/"><strong>{a}</strong><span>{n}</span></a>') for s, a, n in L)
    return f'<section class="gundem"><div class="gundem-bas"><span class="rozet">Gündem</span><h2>Yılbaşı gündemi</h2></div><div class="gundem-grid">{kutu}</div></section>'

GUNDEM_HTML = gundem(None)

def asgari_aciklandi(a, slug):
    """2027 asgari ücreti açıklandıktan sonraki sayfa (donem.ASG_2027_BRUT dolu)."""
    b26, n26 = ASG_BRUT, ASG_NET
    tarih = f"{a['tarih']} tarihinde " if a["tarih"] else ""
    fark = lambda x, y: ("+" if y >= x else "−") + fmt(abs(y - x))
    ana = [["Brüt aylık", fmt(b26), f"<strong>{fmt(a['brut'])}</strong>", fark(b26, a["brut"])],
           ["Net aylık", fmt(n26), f"<strong>{fmt(a['net'])}</strong>", fark(n26, a["net"])],
           ["Günlük brüt (÷ 30)", fmt(b26/30), fmt(a["gunluk"]), fark(b26/30, a["gunluk"])],
           ["Saatlik brüt (÷ 225)", fmt(b26/225), fmt(a["saatlik"]), fark(b26/225, a["saatlik"])],
           ["SGK işçi payı (%14)", fmt(b26*.14), fmt(a["sgk"]), fark(b26*.14, a["sgk"])],
           ["İşsizlik sigortası işçi payı (%1)", fmt(b26*.01), fmt(a["iss"]), fark(b26*.01, a["iss"])]]
    b = a["brut"]
    K = donem.k; D26, D27 = donem.DESTEK_2026, donem.DESTEK_2027
    M = [a["imalat"], a["diger"], a["indirimsiz"]]
    isveren = [["Brüt ücret"] + [fmt(b)]*3,
               ["SGK işveren payı", f"{fmt(K(b*.1675))} (%16,75)", f"{fmt(K(b*.1975))} (%19,75)", f"{fmt(K(b*.2175))} (%21,75)"],
               ["İşsizlik sigortası işveren payı (%2)"] + [fmt(K(b*.02))]*3,
               ["<strong>Toplam aylık maliyet</strong>"] + [f"<strong>{fmt(m)}</strong>" for m in M],
               [f"Asgari ücret desteği ({fmt0(D27)} TL) düşülünce"] + [fmt(m - D27) for m in M]]
    bagli = [["SGK prime esas kazanç tabanı", fmt(b26), fmt(b), "brüt asgari ücret"],
             ["SGK prime esas kazanç tavanı", fmt(b26*9), fmt(a["tavan"]), "brütün 9 katı"],
             ["İşsizlik maaşı tabanı (brüt)", fmt(b26*.4), fmt(a["iss_taban"]), "brütün %40'ı"],
             ["İşsizlik maaşı tavanı (brüt)", fmt(b26*.8), fmt(a["iss_tavan"]), "brütün %80'i"],
             ["Genel sağlık sigortası primi", fmt(b26*.03), fmt(a["gss"]), "brütün %3'ü"],
             ["Damga vergisi istisnası (aylık)", fmt(b26*.00759), fmt(a["damga_ist"]), "brüt × ‰7,59"],
             ["Gelir vergisi istisnası (Ocak)", fmt(donem.k(n26*.15)), fmt(a["gv_ocak_ist"]), "net matrah × %15"]]
    z = pct(a["zam"]*100)
    body = f"""<h1>2027 asgari ücret açıklandı: net {fmt(a['net'])} TL</h1>
<p class="sub">2027'de geçerli asgari ücret {tarih}brüt <strong>{fmt(b)} TL</strong>, net <strong>{fmt(a['net'])} TL</strong> olarak açıklandı; artış {z}. Yeni ücret 1 Ocak 2027'den itibaren geçerli. Aşağıda 2026 ile karşılaştırma, işveren maliyeti, asgari ücrete bağlı diğer rakamlar ve hesabın adımları var.</p>
{durum(f"2027 asgari ücreti brüt {fmt(b)} TL, net {fmt(a['net'])} TL. Karar {donem.ASG_2027_RG} Resmî Gazete'de yayımlandı. 2027 gelir vergisi dilimleri de 31 Aralık'ta yayımlandı; ilk dilim 240.000 TL. Asgari ücretin üstündeki maaşların 2027 neti için <a href='/maas-hesaplama/?brut=50000&yil=2027'>maaş aracını</a> kullanın.", "31 Aralık 2026")}
<section class="card"><h2>2026 ve 2027 asgari ücret karşılaştırması (TL)</h2>
{tbl(["Kalem", "2026", "2027", "Fark"], ana)}
<p><a {BTN} href="/ocak-2027-zam-hesaplama/?grup=asgari">Zam aracında aç</a></p></section>
<section class="card"><h2>2027 asgari ücretin işverene maliyeti (TL)</h2>
{tbl(["Kalem", "İmalat (5 puan indirim)", "Diğer sektörler (2 puan indirim)", "İndirimsiz"], isveren)}
<p>İmalat sektöründeki 5 puanlık indirim 31 Aralık 2027'ye kadar uzatıldı (12145 sayılı Cumhurbaşkanı Kararı, Resmî Gazete 24.12.2026).</p>
<p>İşverene verilen aylık asgari ücret desteği {fmt0(D26)} TL'den <strong>{fmt0(D27)} TL</strong>'ye çıkıyor: tutarı Çalışma ve Sosyal Güvenlik Bakanı açıkladı, Komisyon kararında da önerildi. 2027'nin kapsamı ile usul ve esasları ayrıca düzenlenecek. Destek koşulları sağlayan işyerlerine ve çalışılan gün sayısına göre verilir; son satır tam ay çalışan ve destekten yararlanan bir işçi içindir.</p></section>
<section class="card"><h2>Net asgari ücret adım adım</h2><ol class="steps">
<li>Brüt ücretten %14 SGK işçi payı düşülür: {fmt(b)} × 0,14 = {fmt(a['sgk'])} TL.</li>
<li>%1 işsizlik sigortası işçi payı düşülür: {fmt(b)} × 0,01 = {fmt(a['iss'])} TL.</li>
<li>Gelir vergisi ve damga vergisi kesilmez: asgari ücret tutarına kadar olan ücret istisnadır.</li>
<li>Net: {fmt(b)} − {fmt(a['sgk'])} − {fmt(a['iss'])} = <strong>{fmt(a['net'])} TL</strong>.</li></ol></section>
<section class="card"><h2>Asgari ücretle birlikte değişen rakamlar (TL)</h2>
{tbl(["Kalem", "2026", "2027", "Nasıl bağlı"], bagli)}
<p>Asgari ücretin üstünde maaş alanlar da etkilenir: asgari ücrete denk gelen kısmın vergisi herkesin vergisinden düşüldüğü için Ocak'ta her çalışanın gelir vergisi {fmt(a['gv_ocak_ist'] - donem.k(n26*.15))} TL daha az kesilir. Vergi dilimleri de yükseldiği için kesin net tutarı görmek üzere <a href="/maas-hesaplama/">maaş aracını</a> kullanın.</p>
<p>İlgili araçlar: <a href="/issizlik-maasi-hesaplama/">işsizlik maaşı</a> · <a href="/kidem-tazminati-hesaplama/">kıdem tazminatı</a> · <a href="/2027-kidem-tazminati-tavani/">2027 kıdem tavanı</a></p></section>
{faq([
 ("2027 asgari ücret ne kadar?", f"Brüt {fmt(b)} TL, net {fmt(a['net'])} TL. 2026'ya göre artış {z}; net ücret {fmt(a['net_fark'])} TL arttı."),
 ("Yeni asgari ücret ne zaman geçerli, zamlı maaş ne zaman ödenir?", "1 Ocak 2027'den itibaren geçerlidir. Ocak ayında çalışılan sürenin ücreti, işyerinin ödeme gününe göre genellikle Ocak sonunda veya Şubat başında yeni tutarla ödenir."),
 ("Asgari ücretli 2027'de vergi öder mi?", "Hayır. Asgari ücret tutarına kadar olan ücret gelir ve damga vergisinden istisnadır; asgari ücretliden yalnızca %14 SGK ve %1 işsizlik primi kesilir, bu yüzden net = brüt × 0,85."),
 ("Asgari ücretin işverene maliyeti ne kadar?", f"5 puanlık prim indirimiyle (imalat) aylık {fmt(a['imalat'])} TL, 2 puanlık indirimle (diğer sektörler) {fmt(a['diger'])} TL. İndirim yoksa {fmt(a['indirimsiz'])} TL."),
 ("2027 asgari ücret desteği ne kadar?", f"İşverene aylık {fmt0(D27)} TL olarak açıklandı; 2026'da {fmt0(D26)} TL idi. Kapsamı ve koşulları 2027 için ayrıca düzenlenecek. Bu destek işverene verilir, çalışanın net maaşını değiştirmez."),
 ("2027'de ara zam olacak mı?", "Açıklanmış bir ara zam kararı yok. Ara zam ancak Asgari Ücret Tespit Komisyonunun yıl içinde yeniden toplanmasıyla mümkündür."),
 ("Asgari ücret artınca SGK tavanı ve işsizlik maaşı ne olur?", f"SGK tavanı brütün 9 katına ({fmt(a['tavan'])} TL) çıkar. İşsizlik maaşının tavanı brüt asgari ücretin %80'i olduğu için {fmt(a['iss_tavan'])} TL'ye yükselir."),
])}
{gundem(slug)}"""
    ttl = f"2027 Asgari Ücret Açıklandı: Net {fmt(a['net'])} TL, Brüt {fmt(b)} TL ({z} Zam)"
    dsc = f"2027 asgari ücret {tarih}açıklandı: brüt {fmt(b)} TL, net {fmt(a['net'])} TL, artış {z}. İşveren maliyeti, SGK taban-tavan, işsizlik maaşı ve adım adım net hesabı."
    return body, ttl, dsc

def yilbasi_sayfalari(page, SITE):
    urls = []
    e5 = bes_aylik(); f5, m5 = memur(e5)

    # ---------- 1) 2027 asgari ücret ----------
    slug = "2027-asgari-ucret"
    zamlar = [20, 25, 30, 35, 40]
    rows = []
    for z in zamlar:
        b = round(ASG_BRUT * (1 + z / 100), 2); n = b * 0.85
        rows.append([f"%{z}", fmt(b), f"<strong>{fmt(n)}</strong>", fmt(b * 1.1875), fmt(b * 1.2175), fmt(b * 9)])
    b46 = 46000 / 0.85
    rows.append(["TÜRK-İŞ talebi (net 46.000)", fmt(b46), "<strong>46.000,00</strong>", fmt(b46 * 1.1875), fmt(b46 * 1.2175), fmt(b46 * 9)])
    body = f"""<h1>2027 asgari ücret ne kadar olacak?</h1>
<p class="sub">2027 asgari ücreti henüz açıklanmadı. Bu sayfada komisyon takvimi, 2026 rakamları, zam senaryolarına göre brüt/net tutarlar ve asgari ücrete bağlı değişen diğer rakamlar var. <strong>Açıklandığı gün bu sayfa güncellenir.</strong></p>
{durum("Komisyon 9 ve 15 Aralık'ta iki kez toplandı; iki toplantıda da rakam açıklanmadı. TÜRK-İŞ (net 46.000 TL talebiyle) toplantılara katılmıyor. Bakan Işıkhan üçüncü toplantının bu hafta yapılacağını söyledi; geçen yıl karar üçüncü toplantının ardından 23 Aralık'ta açıklanmıştı. Kararın 31 Aralık'a kadar açıklanması ve yeni ücretin 1 Ocak 2027'de yürürlüğe girmesi hedefleniyor.")}
<section class="card"><h2>Zam oranına göre 2027 asgari ücret senaryoları</h2>
<p>Asgari ücretten gelir ve damga vergisi kesilmediği için net ücret brütün %85'idir (%14 SGK + %1 işsizlik). İşveren maliyeti 5 puanlık SGK teşvikiyle (imalat) brütün %118,75'i, 2 puanlık teşvikle (diğer sektörler) %121,75'idir.</p>
{tbl(["Zam", "Brüt", "Net", "İşveren maliyeti (imalat)", "İşveren maliyeti (diğer)", "SGK tavanı (9 × brüt)"], rows)}
<p class="small">2026: brüt {fmt(ASG_BRUT)} TL, net {fmt(ASG_NET)} TL. Senaryo tutarları yuvarlanmamış hesaptır; komisyon genellikle brütü tam liraya yuvarlar.</p>
<p><a {BTN} href="/ocak-2027-zam-hesaplama/?grup=asgari">Kendi beklentimle hesapla</a></p></section>
<section class="card"><h2>Net asgari ücret adım adım nasıl hesaplanır?</h2><ol class="steps">
<li>Brüt ücretten %14 SGK işçi payı düşülür: {fmt(ASG_BRUT)} × 0,14 = {fmt(ASG_BRUT*0.14)} TL.</li>
<li>%1 işsizlik sigortası işçi payı düşülür: {fmt(ASG_BRUT*0.01)} TL.</li>
<li>Gelir vergisi ve damga vergisi, asgari ücret tutarına kadar olan ücretlerde istisnadır (2022'den beri); kesinti yok.</li>
<li>Net: {fmt(ASG_BRUT)} − {fmt(ASG_BRUT*0.14)} − {fmt(ASG_BRUT*0.01)} = <strong>{fmt(ASG_NET)} TL</strong>. Aynı formül 2027 brütüne uygulanır.</li></ol></section>
<section class="card"><h2>Asgari ücretle birlikte değişen rakamlar</h2>
{tbl(["Kalem", "2026 değeri", "Nasıl bağlı"], [
 ["SGK prime esas kazanç tavanı", fmt(ASG_BRUT*9), "brütün 9 katı"],
 ["İşsizlik maaşı tabanı / tavanı (brüt)", f"{fmt(ASG_BRUT*0.4)} / {fmt(ASG_BRUT*0.8)}", "brütün %40'ı / %80'i"],
 ["Gelir vergisi asgari ücret istisnası", "aylık asgari ücretin vergisi kadar", "tüm ücretlilerin vergisinden düşülür"],
 ["Genel sağlık sigortası primi (gelir testi)", fmt(ASG_BRUT*0.03), "brütün %3'ü"],
 ["Asgari ücret desteği (işverene)", "aylık sabit tutar, yasayla belirlenir", "2027 için yeni düzenleme bekleniyor"],
])}
<p>Asgari ücretin üstündeki maaşlar da dolaylı etkilenir: istisna tutarı yükseldiği için tüm çalışanların gelir vergisi bir miktar azalır. 2027'de ayrıca gelir vergisi dilimleri yeniden değerleme oranı (%27,83) ile yükseldi; ilk dilim 190.000 TL'den 240.000 TL'ye çıktı.</p></section>
{faq([
 ("2027 asgari ücret ne zaman açıklanacak?", "Komisyon 9 ve 15 Aralık'ta toplandı, rakam vermedi; üçüncü toplantı bu hafta. Geçmiş yıllarda karar Aralık'ın son haftasında açıklandı; 2027 ücretinin de 31 Aralık'tan önce duyurulması ve 1 Ocak'ta yürürlüğe girmesi bekleniyor."),
 ("Asgari ücreti kim belirliyor?", "15 üyeli Asgari Ücret Tespit Komisyonu: 5 hükümet, 5 işveren (TİSK), 5 işçi (TÜRK-İŞ) temsilcisi. Karar oy çokluğuyla alınır; işçi tarafı katılmasa da karar alınabilir."),
 ("2027'de yılda iki kez zam olacak mı?", "2026'da tek zam yapıldı. İkinci bir artış ancak komisyonun yıl ortasında yeniden toplanmasıyla mümkündür; şu an böyle bir karar yok."),
 ("Asgari ücretli 2027'de vergi ödeyecek mi?", "Asgari ücret tutarına kadar olan ücretler gelir ve damga vergisinden istisnadır; bu uygulama devam ettiği sürece net = brüt × 0,85."),
 ("Zam oranı neye göre belirleniyor?", "Yasal bir formül yoktur. Komisyon enflasyon, geçim endeksleri (TÜRK-İŞ açlık sınırı), büyüme ve işveren maliyetlerini tartışır; sonuç siyasi bir uzlaşmadır."),
])}
{gundem(slug)}"""
    a = donem.asg27()
    if a:
        body, ttl, dsc = asgari_aciklandi(a, slug)
        page(slug, ttl, dsc, body, "maas-hesaplama")
    else:
        page(slug, "2027 Asgari Ücret Ne Kadar Olacak? Net, Brüt ve Zam Senaryoları",
             "2027 asgari ücret henüz açıklanmadı: komisyon takvimi, %20–%40 zam senaryolarında brüt ve net tutar, işveren maliyeti, SGK tavanı. Açıklanınca güncellenir.", body, "maas-hesaplama")
    urls.append(f"{SITE}/{slug}/")

    # ---------- 2) Ocak 2027 memur zammı ----------
    slug = "ocak-2027-memur-zammi"
    sen = []
    for a in SENARYO:
        e6 = alti_aylik(a); f, m = memur(e6)
        sen.append([pct(a), pct(e6*100), pct(f*100), f"<strong>{pct(m*100)}</strong>", fmt(60000*(1+m))])
    maaslar = [40000, 50000, 60000, 75000, 90000, 110000, 150000]
    _, m15 = memur(alti_aylik(1.5)); _, m25 = memur(alti_aylik(2.5))
    mrows = [[f"{fmt0(x)} TL", fmt(x*(1+m5)), fmt(x*(1+m15)), fmt(x*(1+m25))] for x in maaslar]
    aylist = ", ".join(f"{a} %{o:.2f}".replace(".", ",") for a, o in TUFE)
    body = f"""<h1>Ocak 2027 memur zammı ne kadar olacak?</h1>
<p class="sub">Memur ve memur emeklileri Ocak 2027'de <strong>%5 toplu sözleşme zammı + enflasyon farkı</strong> alacak. Beş aylık veriyle zam şimdilik <strong>{pct(m5*100)}</strong>; kesin oran Aralık enflasyonuyla 4 Ocak 2027'de belli olacak ve bu sayfa o gün güncellenecek.</p>
{durum(f"Temmuz–Kasım 2026 TÜFE birikimli {pct(e5*100)} ({aylist}). Enflasyon farkı {pct(f5*100)}, toplam zam {pct(m5*100)} olarak kesinleşti; Aralık verisi bunun üzerine eklenecek.")}
<section class="card"><h2>Aralık enflasyonuna göre senaryolar</h2>
{tbl(["Aralık TÜFE", "6 aylık enflasyon", "Enflasyon farkı", "Toplam zam", "60.000 TL maaş"], sen)}
<p class="small">Merkez Bankası Aralık anketinde aylık enflasyon beklentisi %0,79. Hükümetin ek "refah payı" vermesi halinde oran bunun üzerine çıkar.</p>
<p><a {BTN} href="/ocak-2027-zam-hesaplama/?grup=memur">Kendi maaşımla hesapla</a></p></section>
<section class="card"><h2>Maaşa göre zamlı tutar</h2>
{tbl(["Mevcut maaş / aylık", f"Kesinleşen ({pct(m5*100)})", f"Aralık %1,5 ise ({pct(m15*100)})", f"Aralık %2,5 ise ({pct(m25*100)})"], mrows)}</section>
<section class="card"><h2>Hesap adım adım</h2><ol class="steps">
<li>Temmuz–Kasım aylık TÜFE oranları zincirlenir: {aylist} → <strong>{pct(e5*100)}</strong>.</li>
<li>Temmuz 2026'da verilen toplu sözleşme zammı %7'ydi. Enflasyon bunu aştığı için fark doğar: (1 + {pct(e5*100)}) ÷ 1,07 − 1 = <strong>{pct(f5*100)}</strong>.</li>
<li>Ocak 2027 toplu sözleşme zammı %5; iki artış bileşik uygulanır: (1 + {pct(f5*100)}) × 1,05 − 1 = <strong>{pct(m5*100)}</strong>.</li>
<li>Aralık TÜFE açıklanınca 6 aylık enflasyon ve fark yeniden hesaplanır; örneğin Aralık %1,5 gelirse toplam zam {pct(m15*100)} olur.</li></ol>
<div class="rule"><strong>Enflasyon farkı = (1 + 6 aylık TÜFE) ÷ 1,07 − 1 &nbsp;·&nbsp; Toplam zam = (1 + fark) × 1,05 − 1</strong></div></section>
{faq([
 ("Memur zammı ne zaman kesinleşir, maaşa ne zaman yansır?", "TÜİK Aralık enflasyonunu 4 Ocak 2027'de açıklar; zam oranı o gün kesinleşir. Memur maaşları 15 Ocak'ta zamlı ödenir; emekli aylıkları ayın ilk haftasından itibaren."),
 ("Enflasyon farkı neden %5'in üstüne değil %7'nin üstüne hesaplanıyor?", "Fark, geçmiş dönemin enflasyonunu o dönem için verilmiş zamla karşılaştırır. Temmuz–Aralık 2026 için verilen zam %7'ydi; Ocak 2027'deki %5 ise gelecek dönemin zammıdır ve farkın üzerine eklenir."),
 ("Memur emeklisi de aynı zammı alır mı?", "Evet; memur emeklileri çalışan memurla aynı oranda (toplu sözleşme + enflasyon farkı) artış alır. SSK ve Bağ-Kur emeklileri ise yalnızca 6 aylık enflasyon oranında zam alır."),
 ("Refah payı olacak mı?", "Toplu sözleşmede yok; hükümet isterse ek artış yapabilir. Geçmişte Ocak 2023'te ek artış verilmişti; 2027 için açıklanmış bir karar yok."),
 ("En düşük memur maaşı ne olacak?", "En düşük memur maaşı da aynı oranda artar; kesin tutar katsayılar açıklanınca belli olur."),
])}
{gundem(slug)}"""
    page(slug, f"Ocak 2027 Memur Zammı Ne Kadar? Kesinleşen {pct(m5*100)} ve Aralık Senaryoları",
         f"Ocak 2027 memur ve memur emeklisi zammı: %5 toplu sözleşme + enflasyon farkı. 5 aylık veriyle {pct(m5*100)} kesinleşti; Aralık TÜFE senaryoları, maaşa göre zamlı tutar tablosu, adım adım hesap.", body, "ocak-2027-zam-hesaplama")
    urls.append(f"{SITE}/{slug}/")

    # ---------- 3) Ocak 2027 emekli zammı ----------
    slug = "ocak-2027-emekli-zammi"
    sen = [[pct(a), f"<strong>{pct(alti_aylik(a)*100)}</strong>", fmt(30000*(1+alti_aylik(a))), fmt(EN_DUSUK_EMEKLI*(1+alti_aylik(a)))] for a in SENARYO]
    ayl = [23552, 25000, 30000, 35000, 40000, 50000, 60000, 75000]
    e15, e25 = alti_aylik(1.5), alti_aylik(2.5)
    erows = [[f"{fmt0(x)} TL" + (" (taban)" if x == 23552 else ""), fmt(x*(1+e5)), fmt(x*(1+e15)), fmt(x*(1+e25))] for x in ayl]
    body = f"""<h1>Ocak 2027 emekli zammı ne kadar olacak?</h1>
<p class="sub">SSK (4/a) ve Bağ-Kur (4/b) emeklilerinin Ocak zammı, Temmuz–Aralık 2026 altı aylık TÜFE'ye eşittir. Beş aylık veriyle zam şimdilik <strong>{pct(e5*100)}</strong>; Aralık enflasyonu 4 Ocak 2027'de açıklanınca kesinleşecek ve bu sayfa güncellenecek.</p>
{durum(f"Temmuz %1,78, Ağustos %1,84, Eylül %1,84, Ekim %2,58, Kasım %1,11 → birikimli {pct(e5*100)}. Aralık %1 gelirse zam {pct(alti_aylik(1)*100)}, %2 gelirse {pct(alti_aylik(2)*100)}. Memur emeklisinin hesabı farklıdır: <a href='/ocak-2027-memur-zammi/'>Ocak 2027 memur zammı</a>.")}
<section class="card"><h2>Aralık enflasyonuna göre senaryolar</h2>
{tbl(["Aralık TÜFE", "Zam oranı (6 aylık TÜFE)", "30.000 TL aylık", "En düşük aylık (23.552)"], sen)}
<p><a {BTN} href="/ocak-2027-zam-hesaplama/?grup=ssk">Kendi aylığımla hesapla</a></p></section>
<section class="card"><h2>Aylığa göre zamlı tutar</h2>
{tbl(["Mevcut aylık", f"Kesinleşen ({pct(e5*100)})", f"Aralık %1,5 ise ({pct(e15*100)})", f"Aralık %2,5 ise ({pct(e25*100)})"], erows)}
<p class="small">Zam, SGK kayıtlarındaki kök aylığa uygulanır. 23.552 TL kanuni taban tutardır; zamlı kök aylık yeni taban tutarın altında kalırsa taban ödenir. Taban tutarın 2027'de artırılıp artırılmayacağı yasayla belirlenir.</p></section>
<section class="card"><h2>Hesap adım adım</h2><ol class="steps">
<li>Aylık TÜFE oranları toplanmaz, zincirlenir: 1,0178 × 1,0184 × 1,0184 × 1,0258 × 1,0111 − 1 = <strong>{pct(e5*100)}</strong> (beş ay).</li>
<li>Aralık oranı eklenir: (1 + {pct(e5*100)}) × (1 + Aralık) − 1. Aralık %1,5 ise <strong>{pct(e15*100)}</strong>.</li>
<li>Zamlı aylık = mevcut aylık × (1 + zam). 30.000 TL için 30.000 × {f'{1+e15:.4f}'.replace('.', ',')} = <strong>{fmt(30000*(1+e15))} TL</strong>.</li>
<li>Bayram ikramiyesi ve ek ödeme (%4) ayrıca hesaplanır; ek ödeme zamlı aylık üzerinden verilir.</li></ol></section>
{faq([
 ("Emekli zammı ne zaman belli olur, ne zaman ödenir?", "4 Ocak 2027'de Aralık TÜFE ile kesinleşir. Zamlı aylıklar tahsis numarasının son rakamına göre SSK emeklilerine 17–26 Ocak'ta, Bağ-Kur emeklilerine 25–28 Ocak'ta yatar."),
 ("Refah payı veya seyyanen zam olacak mı?", "Yasal zam yalnızca enflasyon kadardır; refah payı ayrı bir yasal düzenleme gerektirir. Basına yansıyan taslaklarda herkese eşit bir taban tutar artı prim günü ve yaşa göre kademeli ek ödeme (60-30-10 formülü) ile en düşük aylığın 30 bin TL civarına çıkarılması konuşuluyor; bunlar kulis bilgisidir, kesinleşmiş bir karar yok. En düşük aylığı ve diğer emeklilere ek artışı içerdiği bildirilen kanun teklifi 23 Aralık'ta milletvekillerinin imzasına açıldı; tutar ve oranlar teklif Meclis Başkanlığına sunulunca belli olacak. Görüşmelerin Ocak'ın ilk yarısında yapılması bekleniyor. Bu sayfa karar açıklanınca güncellenir."),
 ("En düşük emekli aylığı 2027'de artacak mı?", "23.552 TL taban tutar kanunla belirlenir ve genellikle Ocak'ta Meclis'te güncellenir. Yeni tutarı belirleyecek teklif imza aşamasında, rakam henüz açıklanmadı; enflasyon zammı kök aylığa uygulanır, tabana otomatik yansımaz."),
 ("Memur emeklisinin zammı neden farklı?", "Memur emeklisi toplu sözleşme zammı (%5) + enflasyon farkı alır; SSK/Bağ-Kur emeklisi doğrudan 6 aylık enflasyonu alır. Enflasyon yüksek olduğunda SSK zammı daha yüksek çıkar."),
 ("Temmuz 2027 zammı ne olacak?", "Ocak–Haziran 2027 altı aylık TÜFE kadar; ilk veri Ocak enflasyonuyla 3 Şubat 2027'de gelir."),
])}
{gundem(slug)}"""
    page(slug, f"Ocak 2027 Emekli Zammı Ne Kadar? SSK ve Bağ-Kur İçin Kesinleşen {pct(e5*100)}",
         f"Ocak 2027 SSK ve Bağ-Kur emekli zammı 5 aylık veriyle {pct(e5*100)}; Aralık TÜFE senaryoları, aylığa göre zamlı tutar tablosu ve en düşük emekli aylığı. 4 Ocak'ta güncellenir.", body, "ocak-2027-zam-hesaplama")
    urls.append(f"{SITE}/{slug}/")

    # ---------- 4) 2027 kıdem tazminatı tavanı ----------
    slug = "2027-kidem-tazminati-tavani"
    sen = [[pct(a), pct(memur(alti_aylik(a))[1]*100), f"<strong>{fmt(KIDEM_TAVAN*(1+memur(alti_aylik(a))[1]))}</strong>"] for a in SENARYO]
    tarih = [("Ocak–Haziran 2027", "açıklanacak (≥ " + fmt(KIDEM_TAVAN*(1+m5)) + ")"), ("Temmuz–Aralık 2026", fmt(73729.87)), ("Ocak–Haziran 2026", fmt(64948.77)), ("Temmuz–Aralık 2025", fmt(53919.68)), ("Ocak–Haziran 2025", fmt(46655.43)), ("Temmuz–Aralık 2024", fmt(41828.42)), ("Ocak–Haziran 2024", fmt(35058.58)), ("Temmuz–Aralık 2023", fmt(23489.83)), ("Ocak–Haziran 2023", fmt(19982.83))]
    t15 = KIDEM_TAVAN*(1+m15)
    body = f"""<h1>2027 kıdem tazminatı tavanı ne kadar olacak?</h1>
<p class="sub">Kıdem tazminatı tavanı, en yüksek devlet memuruna ödenen bir yıllık emekli ikramiyesine eşittir ve memur maaş katsayısıyla birlikte her Ocak ve Temmuz'da artar. Ocak 2027 tavanı, memur zammı oranında yükselecek: beş aylık veriyle en az <strong>{fmt(KIDEM_TAVAN*(1+m5))} TL</strong>.</p>
{durum(f"Temmuz–Aralık 2026 tavanı {fmt(KIDEM_TAVAN)} TL. Memur zammı şimdilik {pct(m5*100)} ({pct(e5*100)} beş aylık TÜFE üzerinden); kesin oran 4 Ocak 2027'de, tavan tutarı ise Hazine ve Maliye Bakanlığı genelgesiyle Ocak başında açıklanır. Bu sayfa o gün güncellenir.")}
<section class="card"><h2>Aralık enflasyonuna göre tavan senaryoları</h2>
{tbl(["Aralık TÜFE", "Memur zammı", "Ocak–Haziran 2027 tavanı"], sen)}
<p class="small">Hesap: {fmt(KIDEM_TAVAN)} × (1 + memur zammı). Refah payı verilirse tavan da o oranda artar.</p>
<p><a {BTN} href="/kidem-tazminati-hesaplama/">Kıdem ve ihbar tazminatı hesapla</a></p></section>
<section class="card"><h2>Tavan kimleri etkiler?</h2>
<p>Aylık giydirilmiş brüt ücreti tavanın üstünde olanların kıdem tazminatı, ücret yerine tavan üzerinden hesaplanır. Örneğin 100.000 TL brüt ücretle 10 yıl çalışan birinin kıdemi 1.000.000 TL değil, 10 × tavan olur: bugün {fmt(10*KIDEM_TAVAN)} TL; Aralık %1,5 gelirse Ocak'ta {fmt(10*t15)} TL. Tavanın üstünde ücret alıyorsanız çıkış tarihini Ocak'a ertelemek tazminatı artırır.</p>
<ol class="steps"><li>Mevcut tavan: {fmt(KIDEM_TAVAN)} TL (Temmuz–Aralık 2026).</li>
<li>Ocak 2027 memur zammı: kesinleşen {pct(m5*100)}, Aralık %1,5 ile {pct(m15*100)}.</li>
<li>Yeni tavan: {fmt(KIDEM_TAVAN)} × {f'{1+m15:.4f}'.replace('.', ',')} = <strong>{fmt(t15)} TL</strong> (Aralık %1,5 senaryosu).</li>
<li>Tavan, işten çıkış tarihindeki tutardır; 1 Ocak 2027 ve sonrası çıkışlarda yeni tavan uygulanır.</li></ol></section>
<section class="card"><h2>Kıdem tazminatı tavanı yıllara göre</h2>{tbl(["Dönem", "Tavan (TL)"], tarih)}</section>
{faq([
 ("Kıdem tazminatı tavanı nasıl belirleniyor?", "1475 sayılı İş Kanunu m.14: tavan, Emekli Sandığı'na tabi en yüksek devlet memuruna (Cumhurbaşkanlığı İdari İşler Başkanı) bir hizmet yılı için ödenen emekli ikramiyesini geçemez. Bu tutar memur maaş katsayısına bağlıdır; katsayı Ocak ve Temmuz'da değişince tavan da değişir."),
 ("Tavan ne zaman açıklanır?", "Memur zammı 4 Ocak'ta kesinleşir; Hazine ve Maliye Bakanlığı katsayıları ve tavanı Ocak'ın ilk günlerinde genelgeyle duyurur."),
 ("Tavan brüt mü net mi?", "Brüt giydirilmiş ücretle karşılaştırılır. Kıdem tazminatından yalnızca binde 7,59 damga vergisi kesilir; gelir vergisi ve SGK kesintisi yoktur."),
 ("Ücretim tavanın üstünde, Aralık'ta mı Ocak'ta mı ayrılmalıyım?", "Tavan Ocak'ta artacağı için çıkış tarihi 1 Ocak 2027 ve sonrasıysa her hizmet yılı için yaklaşık %7–9 daha yüksek tazminat alırsınız. Çıkış tarihi işverenle anlaşmaya bağlıdır."),
])}
{gundem(slug)}"""
    page(slug, f"2027 Kıdem Tazminatı Tavanı Ne Kadar Olacak? (Ocak 2027, En Az {fmt(KIDEM_TAVAN*(1+m5))} TL)",
         f"Ocak 2027 kıdem tazminatı tavanı: {fmt(KIDEM_TAVAN)} TL × memur zammı. Kesinleşen {pct(m5*100)} ile en az {fmt(KIDEM_TAVAN*(1+m5))} TL; Aralık TÜFE senaryoları ve 2023–2026 tavan tablosu.", body, "kidem-tazminati-hesaplama")
    urls.append(f"{SITE}/{slug}/")
    return urls
