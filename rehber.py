"""Rehber yazıları: /rehber/<slug>/ ve /rehber/ ana sayfası. build.py çağırır."""
import json, re, datetime, donem
from sayfalar import fmt, fmt0, pct

TARIH = "2026-12-14"
BTN = 'style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none;margin-right:8px"'

def tbl(head, rows):
    return '<div class="scroll"><table><thead><tr>' + "".join(f"<th{' class=n' if i else ''}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"

def steps(items): return '<ol class="steps">' + "".join(f"<li>{x}</li>" for x in items) + "</ol>"
def rule(t): return f'<div class="rule"><strong>{t}</strong></div>'
def card(h2, inner): return f'<section class="card prose"><h2>{h2}</h2>{inner}</section>'
def araclar(links): return '<p>' + "".join(f'<a {BTN} href="{u}">{t}</a>' for u, t in links) + '</p>'

def faq_html(items):
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return '<section class="card"><h2>Sık sorulanlar</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</section>" + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

def article_ld(SITE, slug, title, desc):
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "datePublished": TARIH, "dateModified": "-".join(reversed(GUNCELLEME[slug].split("."))) if slug in GUNCELLEME else TARIH, "inLanguage": "tr",
          "author": {"@type": "Organization", "name": "Adım Adım Hesap", "url": SITE}, "publisher": {"@type": "Organization", "name": "Adım Adım Hesap", "logo": {"@type": "ImageObject", "url": SITE + "/logo-512.png"}},
          "mainEntityOfPage": f"{SITE}/rehber/{slug}/"}
    return f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

# ---------- yardımcı hesaplar ----------
def taksit(P, r, n): return P * r * (1 + r) ** n / ((1 + r) ** n - 1)

def net_maas_ocak(brut, asg=33030.0):
    sgk, iss = brut * 0.14, brut * 0.01
    matrah = brut - sgk - iss
    gv = matrah * 0.15                      # Ocak: ilk dilim
    gv_ist = asg * 0.85 * 0.15
    damga = brut * 0.00759; damga_ist = asg * 0.00759
    gv_net = donem.k(max(0, gv - gv_ist)); d_net = donem.k(max(0, damga - damga_ist))   # araçla aynı: kesintiler kuruşa yuvarlanır
    return dict(sgk=sgk, iss=iss, matrah=matrah, gv=gv, gv_ist=gv_ist, gv_net=gv_net, damga=damga, damga_ist=damga_ist, d_net=d_net, net=brut - sgk - iss - gv_net - d_net)

def borclanma_satirlari():
    """5510 m.41 (7566 s.K. ile): doğum %32, diğerleri %45; alt sınır günlük asgari ücret."""
    g26 = donem.ASG_2026_BRUT / 30; g27 = donem.ASG_2027_BRUT / 30 if donem.ASG_2027_BRUT else None
    return [[ad, f"%{o}", fmt(donem.k(g26 * o / 100)), fmt(donem.k(g27 * o / 100)) if g27 else "asgari ücretle belli olur"]
            for ad, o in (("Doğum", 32), ("Askerlik, diğer", 45))]

GUNCELLEME = {s: "24.12.2026" for s in ("kidem-tazminati-kimlere-verilir-nasil-hesaplanir", "ne-zaman-emekli-olurum-eyt-sartlari", "kredi-faizi-nasil-hesaplanir", "issizlik-maasi-sartlari-ne-kadar")}
GUNCELLEME.update({s: "31.12.2026" for s in ("brutten-nete-maas-nasil-hesaplanir", "issizlik-maasi-sartlari-ne-kadar")})
YIL27 = ("brutten-nete-maas-nasil-hesaplanir", "issizlik-maasi-sartlari-ne-kadar")   # 2027 tutarlarıyla yazılı olanlar
REHBERLER = []  # (slug, başlık, kısa açıklama, ikon)

def rehber(slug, title, desc, ikon, h1, sub, govde, faq, ilgili):
    REHBERLER.append((slug, title, desc, ikon))
    return slug, title, desc, f"""<p class="small" style="margin:0 0 6px"><a href="/rehber/">Rehber</a> › {h1}</p>
<h1>{h1}</h1><p class="sub">{sub}</p>
{govde}
{faq_html(faq)}
<section class="card"><h2>İlgili araçlar</h2>{araclar(ilgili)}</section>
<p class="small">Yayın: 14.12.2026{" · Güncelleme: " + GUNCELLEME[slug] if slug in GUNCELLEME else ""} · Oranlar {2027 if slug in YIL27 else 2026} yılı için geçerlidir; yasal değişikliklerde güncellenir. Bilgilendirme amaçlıdır, hukuki veya mali danışmanlık yerine geçmez.</p>"""

def yazilar():
    out = []

    # ===== 1) Brütten nete maaş =====
    m = net_maas_ocak(50000, donem.ASG_2027_BRUT)
    dilim = [["%15", "240.000 TL'ye kadar", "190.000 TL'ye kadar"], ["%20", "240.000 – 500.000 TL", "190.000 – 400.000 TL"], ["%27", "500.000 – 1.900.000 TL", "400.000 – 1.500.000 TL"], ["%35", "1.900.000 – 6.700.000 TL", "1.500.000 – 5.300.000 TL"], ["%40", "6.700.000 TL üstü", "5.300.000 TL üstü"]]
    govde = card("Maaştan hangi kesintiler yapılır?", """<p>Brüt maaş, işverenin sizin için ayırdığı ücrettir; elinize geçen net maaş bundan dört kesinti düşüldükten sonra kalan tutardır. Kesintilerin ikisi sabit oranlı, ikisi ise kazanca göre değişir.</p>""" + tbl(["Kesinti", "Oran", "Neye uygulanır", "Not"], [
        ["SGK işçi primi", "%14", "Brüt ücret (2027 tavanı 386.694 TL)", "Emeklilik, sağlık ve malullük primi"],
        ["İşsizlik sigortası işçi payı", "%1", "Brüt ücret (aynı tavan)", "İşsizlik maaşının kaynağı"],
        ["Gelir vergisi", "%15–%40", "Brüt − SGK − işsizlik = vergi matrahı", "Yıl içinde birikimli matraha göre dilim atlar"],
        ["Damga vergisi", "‰7,59", "Brüt ücret", "Tüm ücret ödemelerinden kesilir"],
    ]) + """<p>2022'den beri her çalışanın ücretinin asgari ücret kadar kısmı gelir ve damga vergisinden istisnadır. Bu yüzden asgari ücretli hiç vergi ödemez; daha yüksek maaş alanlar da asgari ücretin vergisi kadar daha az vergi öder. Eski "AGİ" (asgari geçim indirimi) bu istisnayla birlikte kaldırıldı.</p>""" + rule("Net maaş = Brüt − SGK (%14) − İşsizlik (%1) − (Gelir vergisi − asgari ücret istisnası) − (Damga vergisi − asgari ücret istisnası)")) + \
    card("Adım adım örnek: 50.000 TL brüt, Ocak 2027", steps([
        f"SGK işçi primi: 50.000 × %14 = <strong>{fmt(m['sgk'])} TL</strong>; işsizlik sigortası: 50.000 × %1 = <strong>{fmt(m['iss'])} TL</strong>.",
        f"Gelir vergisi matrahı: 50.000 − {fmt(m['sgk'])} − {fmt(m['iss'])} = <strong>{fmt(m['matrah'])} TL</strong>. Ocak ayında birikimli matrah ilk dilimde, oran %15: {fmt(m['matrah'])} × 0,15 = {fmt(m['gv'])} TL.",
        f"Asgari ücret istisnası düşülür: asgari ücretin matrahı 42.966 × 0,85 = 36.521,10 TL, vergisi × 0,15 = {fmt(m['gv_ist'])} TL. Ödenecek gelir vergisi: {fmt(m['gv'])} − {fmt(m['gv_ist'])} = <strong>{fmt(m['gv_net'])} TL</strong>.",
        f"Damga vergisi: 50.000 × ‰7,59 = {fmt(m['damga'])} TL; istisna 42.966 × ‰7,59 = {fmt(m['damga_ist'])} TL; ödenecek <strong>{fmt(m['d_net'])} TL</strong>.",
        f"Net maaş: 50.000 − {fmt(m['sgk'])} − {fmt(m['iss'])} − {fmt(m['gv_net'])} − {fmt(m['d_net'])} = <strong>{fmt(m['net'])} TL</strong>.",
    ]) + "<p>Aynı brüt ücretle Haziran ayında birikimli matrah 240.000 TL'yi aşar ve aşan kısım %20'den vergilenir; net maaş düşmeye başlar. Yıl sonunda birikimli matrah 510.000 TL olur ve Aralık ayının bir kısmı %27 dilimine girer. Bu yüzden Ocak'taki net ile Aralık'taki net aynı değildir.</p>") + \
    card("2027 gelir vergisi dilimleri (ücret gelirleri)", tbl(["Oran", "2027 birikimli matrah", "2026"], dilim) + "<p>Dilimler birikimli matraha uygulanır: Ocak'tan itibaren matrahlar toplanır, toplam bir dilimin sınırını aştığı ay yalnızca aşan kısım üst oranla vergilenir. 2027 dilimleri 31 Aralık 2026 tarihli Resmî Gazete'de yayımlanan 337 Seri No.lu Gelir Vergisi Genel Tebliği ile belirlendi.</p>") + \
    card("Maaşım yıl içinde neden düşüyor?", "<p>Brüt maaşınız değişmediği hâlde net maaşın yılın ikinci yarısında azalmasının tek sebebi vergi dilimidir. Örneğin 2027'de 50.000 TL brüt alan biri Mayıs sonuna kadar %15 öder, Haziran'da birikimli matrah 240.000 TL'yi geçtiği için o ayın bir kısmı %20'ye tabi olur. Ocak'ta birikim sıfırlanır ve net maaş yeniden yükselir. Yüksek ücretlerde bu düşüş birkaç bin lirayı bulur; işverenle \"net maaş\" anlaşması yaptıysanız brüt yıl içinde artırılarak net sabit tutulur, bu da işveren maliyetini yükseltir.</p>") + \
    card("İşveren maliyeti ne kadar?", "<p>İşveren brüt ücretin üzerine %21,75 SGK işveren primi ve %2 işsizlik sigortası işveren payı öder. Düzenli prim ödeyen işverenlere 5 puan (imalat sanayi) veya 2 puan (diğer sektörler) prim indirimi uygulanır. 50.000 TL brüt ücretin işverene maliyeti indirimle yaklaşık 60.875 TL (diğer sektörler) veya 59.375 TL'dir (imalat).</p>" + rule("İşveren maliyeti = Brüt × (1 + %21,75 − teşvik + %2)"))
    faq = [("Asgari ücretli gelir vergisi öder mi?", "Hayır. Asgari ücret tutarına kadar olan ücret gelir ve damga vergisinden istisnadır; 2027'de brüt 42.966 TL'nin neti 36.521,10 TL'dir (yalnızca %15 SGK ve işsizlik kesintisi)."),
           ("Yemek, yol ve ikramiye nete dahil mi?", "Nakit ödenen yol ve yemek belirli istisna sınırlarını aşarsa vergilendirilir; ikramiye ve prim brüt ücret gibi tüm kesintilere tabidir ve o ayın vergi matrahını yükseltir."),
           ("BES otomatik katılım kesintisi nedir?", "45 yaş altı çalışanlar işe girişte otomatik olarak bireysel emeklilik sistemine dahil edilir; brüt ücretin %3'ü kesilir. İki ay içinde cayılabilir. Kesinti vergi matrahını değiştirmez, net maaştan düşülür."),
           ("Netten brüte nasıl hesaplanır?", "Doğrudan formül yoktur; brüt tahmin edilip net hesaplanır ve hedefe ulaşana kadar düzeltilir. Maaş aracı bunu her ay için otomatik yapar."),
           ("Yıllık izin ücretim ve fazla mesaim nasıl vergilenir?", "Her ikisi de ücret sayılır: SGK, işsizlik, gelir ve damga vergisi kesilir ve ödendiği ayın matrahına eklenir.")]
    out.append(rehber("brutten-nete-maas-nasil-hesaplanir", "Brütten Nete Maaş Nasıl Hesaplanır? 2027 Kesintileri ve Örnek", "Brüt maaştan SGK, işsizlik, gelir vergisi ve damga vergisi nasıl kesilir; asgari ücret istisnası, 2027 vergi dilimleri ve 50.000 TL için adım adım örnek. Maaş yıl içinde neden düşer?", "₺",
        "Brütten nete maaş nasıl hesaplanır?", "Dört kesinti, bir istisna ve yıl içinde değişen vergi dilimi: bordronuzdaki her satırın nereden geldiğini 50.000 TL'lik örnekle anlatıyoruz.", govde, faq,
        [("/maas-hesaplama/", "Maaş hesaplama aracı"), ("/maas-hesaplama/brut-net-maas-tablosu/", "Brüt-net tablosu"), ("/2027-asgari-ucret/", "2027 asgari ücret")]))

    # ===== 2) Kıdem tazminatı =====
    TAVAN = 73729.87
    govde = card("Kıdem tazminatı kimlere verilir?", "<p>Aynı işverende en az <strong>bir tam yıl</strong> çalışan işçi, iş sözleşmesi aşağıdaki nedenlerden biriyle sona ererse kıdem tazminatı alır (1475 sayılı İş Kanunu m.14):</p>" + tbl(["Sona erme nedeni", "Kıdem hakkı"], [
        ["İşveren tarafından fesih (haklı neden dışında; performans, küçülme, iş yeri kapanması)", "Var"],
        ["İşçinin haklı nedenle feshi (ücretin ödenmemesi, SGK'nın eksik bildirilmesi, mobbing, sağlık)", "Var"],
        ["Emeklilik veya yaş dışındaki şartları tamamlayıp SGK'dan yazı alma (15 yıl 3.600 gün)", "Var"],
        ["Erkek işçinin askerlik için ayrılması", "Var"],
        ["Kadın işçinin evlendiği tarihten itibaren 1 yıl içinde ayrılması", "Var"],
        ["İşçinin ölümü (mirasçılara ödenir)", "Var"],
        ["Belirli süreli sözleşmenin süresinin dolması", "Yok (Yargıtay: yenilenmeyen sözleşmelerde kural olarak yok)"],
        ["İstifa (haklı neden olmadan)", "Yok"],
        ["İşverenin ahlak ve iyi niyet kurallarına aykırılık nedeniyle haklı feshi (m.25/II)", "Yok"],
    ]) + "<p>Deneme süresi kıdeme dahildir; ücretsiz izin ve grevde geçen süreler sayılmaz. Aynı işverenin farklı iş yerlerinde geçen süreler birleştirilir. Askerlik dönüşü aynı iş yerine girenlerde, tazminatı ödenmemiş önceki süre de sayılır.</p>") + \
    card("Nasıl hesaplanır?", "<p>Her tam yıl için <strong>30 günlük giydirilmiş brüt ücret</strong> ödenir; yıldan artan aylar ve günler oranlanır. Giydirilmiş ücret, son brüt ücrete düzenli olarak sağlanan yemek, yol, ikramiye, prim, yakacak gibi yan hakların aylık karşılığının eklenmesiyle bulunur.</p>" + steps([
        "Son aylık brüt ücreti bulun; düzenli yan hakları aylığa çevirip ekleyin (yıllık ikramiye ÷ 12, günlük yemek × çalışılan gün gibi).",
        f"Tutarı tavanla karşılaştırın: Temmuz–Aralık 2026 tavanı <strong>{fmt(TAVAN)} TL</strong>. Giydirilmiş ücret tavanı aşıyorsa tavan esas alınır.",
        "Çalışma süresini yıl, ay, gün olarak hesaplayın: brüt kıdem = esas ücret × yıl + esas ücret × ay ÷ 12 + esas ücret × gün ÷ 365.",
        "Yalnızca binde 7,59 damga vergisi kesilir; gelir vergisi ve SGK kesilmez. Net = brüt × (1 − 0,00759).",
    ]) + rule("Brüt kıdem = min(giydirilmiş ücret, tavan) × çalışma yılı (artan süre oranlı) · Net = brüt × 0,99241") + f"<p><strong>Örnek:</strong> 10 yıl çalışan, giydirilmiş brüt ücreti 80.000 TL olan işçi. Ücret tavanın üstünde olduğu için hesap {fmt(TAVAN)} TL üzerinden: {fmt(TAVAN)} × 10 = {fmt(TAVAN*10)} TL brüt; damga vergisi {fmt(TAVAN*10*0.00759)} TL; net <strong>{fmt(TAVAN*10*(1-0.00759))} TL</strong>.</p>") + \
    card("İhbar tazminatı kıdemle karıştırılmasın", "<p>İhbar tazminatı, taraflardan birinin sözleşmeyi ihbar süresine uymadan feshetmesi hâlinde karşı tarafa ödenir; işçi de istifa ederken ihbar süresine uymazsa işverene ihbar tazminatı borçlu olur. Süreler kıdeme göre 2, 4, 6 ve 8 haftadır (6 aya kadar / 6 ay–1,5 yıl / 1,5–3 yıl / 3 yıl üstü). İhbar tazminatı brüt ücret üzerinden hesaplanır ve gelir vergisi ile damga vergisine tabidir; kıdem tazminatından farklı olarak tavan uygulanmaz.</p>") + \
    card("Süre, faiz ve zamanaşımı", "<p>Kıdem tazminatı fesih tarihinde ödenmelidir; geç ödenirse fesih tarihinden itibaren <strong>mevduata uygulanan en yüksek faiz</strong> işler. Alacak için zamanaşımı 2017'den sonraki fesihlerde 5 yıldır. Tazminat alabilmek için önce arabulucuya başvurulur; anlaşma olmazsa iş mahkemesinde dava açılır. İşveren tazminatı taksitle ödemeyi teklif edebilir; kabul zorunlu değildir.</p>")
    faq = [("İstifa edersem kıdem tazminatı alabilir miyim?", "Kural olarak hayır. Ancak ücretin ödenmemesi, primlerin eksik yatırılması, mobbing gibi haklı nedenle fesih, evlilik (kadın, 1 yıl içinde), askerlik ve 15 yıl 3.600 günle alınan SGK yazısı istifa görünümünde olsa da kıdem hakkı doğurur."),
           ("15 yıl 3.600 gün yazısı nedir?", "8 Eylül 1999'dan önce sigortalı olanlar, 15 yıl sigortalılık ve 3.600 prim gününü doldurunca SGK'dan \"kıdem tazminatına esas yazı\" alıp işten ayrılabilir ve kıdem tazminatını alır. Yaş şartı aranmaz; aynı yazı bir kez kullanılır."),
           ("Tavan neden var, 2027'de ne olacak?", "Tavan, en yüksek devlet memurunun bir yıllık emekli ikramiyesine eşittir ve memur zammıyla Ocak–Temmuz'da artar. Ocak 2027 tavanı memur zammı oranında yükselecek; beş aylık veriyle en az 79.214 TL."),
           ("Kıdem tazminatından vergi kesilir mi?", "Yalnızca binde 7,59 damga vergisi kesilir. Tavanı aşan tutar işverenle anlaşarak ödenirse aşan kısım ücret gibi gelir vergisine tabidir."),
           ("Kıdem tazminatı ile işsizlik maaşı birlikte alınır mı?", "Evet. İşveren feshiyle işten ayrılan işçi, şartları taşıyorsa hem kıdem tazminatını hem İŞKUR'dan işsizlik ödeneğini alır.")]
    out.append(rehber("kidem-tazminati-kimlere-verilir-nasil-hesaplanir", "Kıdem Tazminatı Kimlere Verilir, Nasıl Hesaplanır? (2026 Tavanı)", "Kıdem tazminatı şartları, istifa ve haklı fesih halleri, giydirilmiş ücret, 2026 tavanı (73.729,87 TL), damga vergisi, ihbar süreleri ve 10 yıllık örnek hesap.", "📄",
        "Kıdem tazminatı kimlere verilir, nasıl hesaplanır?", "Hangi ayrılışlarda hak doğar, giydirilmiş ücret nedir, tavan kimleri etkiler ve 10 yıllık bir çalışan ne alır: adım adım.", govde, faq,
        [("/kidem-tazminati-hesaplama/", "Kıdem ve ihbar hesaplama"), ("/2027-kidem-tazminati-tavani/", "2027 tavanı"), ("/issizlik-maasi-hesaplama/", "İşsizlik maaşı")]))

    # ===== 3) Emeklilik =====
    govde = card("Emeklilik şartı sigorta giriş tarihinize göre belirlenir", "<p>SSK (4/a) sigortalıları için emeklilik şartları üç dönemde düzenlenmiştir. Belirleyici olan ilk sigortalı olduğunuz tarihtir; 18 yaşından önce sigortalı olanlarda sigortalılık süresi 18 yaşın dolduğu tarihten başlar (prim günleri yine sayılır).</p>" + tbl(["İlk sigorta girişi", "Şart", "Yaş"], [
        ["8 Eylül 1999 ve öncesi (EYT)", "Kadın 20 yıl sigortalılık + 5.000–5.975 gün; erkek 25 yıl + 5.000–5.975 gün (giriş tarihine göre kademeli)", "Yok"],
        ["8 Eylül 1999 ve öncesi – yaştan emeklilik", "15 yıl sigortalılık + 3.600 gün", "Kadın 50–58, erkek 55–60 (kademeli)"],
        ["9 Eylül 1999 – 30 Nisan 2008", "7.000 gün; veya 25 yıl sigortalılık + 4.500 gün", "Kadın 58, erkek 60"],
        ["1 Mayıs 2008 ve sonrası", "7.200 gün; yaştan emeklilikte 5.400 gün", "7.200 gün: kadın 58 / erkek 60, 2036'dan sonra kademeli 65'e; 5.400 gün: 61 / 63, kademeli 65'e"],
    ]) + "<p>Bağ-Kur (4/b) ve memurlarda (4/c) prim günü şartı farklıdır (genellikle 9.000 gün; kadınlarda 7.200). Bu yazı SSK çalışanlarını anlatır.</p>") + \
    card("EYT: 1999 öncesi girişliler için prim günü basamakları", "<p>7438 sayılı Kanun (Mart 2023) ile 8 Eylül 1999 ve öncesi sigortalılar için yaş şartı kaldırıldı. Gereken prim günü, ilk giriş tarihine göre 5.000 ile 5.975 arasında kademelidir:</p>" + tbl(["Erkek – giriş tarihi", "Gün", "Kadın – giriş tarihi", "Gün"], [
        ["23.11.1980 ve öncesi", "5.000", "23.05.1985 ve öncesi", "5.000"],
        ["24.11.1980 – 23.05.1982", "5.075", "24.05.1985 – 23.05.1986", "5.075"],
        ["24.05.1982 – 23.11.1983", "5.150", "24.05.1986 – 23.05.1987", "5.150"],
        ["24.11.1983 – 23.05.1985", "5.225", "24.05.1987 – 23.05.1988", "5.225"],
        ["24.05.1985 – 23.11.1986", "5.300", "24.05.1988 – 23.05.1989", "5.300"],
        ["24.11.1986 – 23.05.1988", "5.375", "24.05.1989 – 23.05.1990", "5.375"],
        ["24.05.1988 – 23.11.1989", "5.450", "24.05.1990 – 23.05.1991", "5.450"],
        ["24.11.1989 – 23.05.1991", "5.525", "24.05.1991 – 23.05.1992", "5.525"],
        ["24.05.1991 – 23.11.1992", "5.600", "24.05.1992 – 23.05.1993", "5.600"],
        ["24.11.1992 – 23.05.1994", "5.675", "24.05.1993 – 23.05.1994", "5.675"],
        ["24.05.1994 – 23.11.1995", "5.750", "24.05.1994 – 23.05.1995", "5.750"],
        ["24.11.1995 – 23.05.1997", "5.825", "24.05.1995 – 23.05.1996", "5.825"],
        ["24.05.1997 – 23.11.1998", "5.900", "24.05.1996 – 23.05.1997", "5.900"],
        ["24.11.1998 – 08.09.1999", "5.975", "24.05.1997 – 08.09.1999", "5.975"],
    ]) + "<p>Sigortalılık süresi (erkek 25, kadın 20 yıl) ilk giriş tarihinden itibaren takvimle dolar; prim günü ise fiilen çalışılan veya borçlanılan günlerdir. İki şart birlikte sağlandığı gün emeklilik başvurusu yapılabilir.</p>") + \
    card("Adım adım: 1995 girişli erkek ne zaman emekli olur?", steps([
        "İlk giriş 10.03.1995 → EYT kapsamında; erkek için 24.05.1994–23.11.1995 basamağı: <strong>5.750 gün</strong> ve 25 yıl sigortalılık.",
        "Sigortalılık süresi 10.03.2020'de doldu (yaş şartı yok).",
        "Prim günü 5.750'ye ulaştıysa hemen; 4.800 günü varsa eksik 950 gün ÷ 30 ≈ 32 ay daha çalışmalı.",
        "Askerlik borçlanması (ör. 18 ay = 540 gün) hem prim gününü artırır hem de giriş tarihini geriye çekerek daha düşük bir basamağa taşıyabilir.",
    ])) + \
    card("2008 sonrası girişliler: yaş kademeli yükseliyor", "<p>1 Mayıs 2008 sonrası sigortalılarda 7.200 günü 2035 sonuna kadar dolduranlar kadın 58 / erkek 60 yaşında emekli olur. 7.200 gün daha geç dolarsa yaş, tamamlanma yılına göre ikişer yıllık dilimlerle artar ve 2048'den sonra kadın-erkek 65 olur. Yaştan emeklilikte (5.400 gün) yaş kadın 61 / erkek 63'ten başlar ve yine 65'e yükselir. Dolayısıyla genç çalışanlar için prim gününü erken tamamlamak, emeklilik yaşını doğrudan düşürür.</p>" + tbl(["7.200 günün tamamlandığı yıl", "Kadın", "Erkek"], [["2035 ve öncesi", "58", "60"], ["2036–2037", "59", "61"], ["2038–2039", "60", "62"], ["2040–2041", "61", "63"], ["2042–2043", "62", "64"], ["2044–2045", "63", "65"], ["2046–2047", "64", "65"], ["2048 ve sonrası", "65", "65"]])) + \
    card("Prim gününü artırmanın yolları", "<p><strong>Askerlik borçlanması</strong> (erkek), <strong>doğum borçlanması</strong> (kadın, her çocuk için 2 yıl, en fazla 3 çocuk), yurt dışı borçlanması ve isteğe bağlı sigorta prim gününü artırır. Borçlanma bedeli, seçtiğiniz günlük kazancın doğumda <strong>%32</strong>'si, askerlik ve diğer borçlanmalarda <strong>%45</strong>'idir (7566 sayılı Kanun; askerlikte oran 2025 sonuna kadar %32 idi).</p>" + tbl(["En az TL/gün", "Oran", "2026", "2027"], borclanma_satirlari()) + "<p>Tutar başvuru tarihindeki asgari ücrete göre hesaplanır: 31 Aralık 2026'ya kadar başvuranlar 2026 tutarını öder. İlk girişten önceki askerlik borçlanması giriş tarihini geri çeker. Doğum borçlanması kural olarak geri çekmez; staj veya çıraklık kaydından sonra, ilk sigorta girişinden önceki doğumlar istisnadır. Kendi tutarınız için <a href=\"/askerlik-dogum-borclanmasi-hesaplama/\">borçlanma aracını</a> kullanın.</p>")
    faq = [("Emeklilik için hem yaş hem gün hem süre gerekli mi?", "Döneme göre değişir: EYT'de yaş yok, süre ve gün var; 1999–2008 girişlilerde gün ve yaş (veya süre + 4.500 gün + yaş); 2008 sonrasında gün ve yaş var, süre şartı yok."),
           ("3.600 günle emekli olunur mu?", "8 Eylül 1999 öncesi girişliler için 15 yıl sigortalılık + 3.600 gün + yaş (kadın 50–58, erkek 55–60 kademeli) ile yaştan emeklilik vardır. Yaş, üç şarttan (15 yıl, 3.600 gün, kadın 50 / erkek 55 yaş) en son dolanın tarihine göre belirlenir; 23.05.1961'den sonra doğan kadınlarda 58, 23.05.1959'dan sonra doğan erkeklerde 60'tır."),
           ("Kısmi emeklilik nedir?", "Normal prim gününü dolduramayanlar için daha az günle (4.500 veya 5.400) ancak daha ileri yaşta emeklilik seçeneğidir; aylık daha düşük bağlanır."),
           ("Emekli olduktan sonra çalışabilir miyim?", "Evet; SSK emeklisi sosyal güvenlik destek primi (SGDP) ile çalışabilir, aylığı kesilmez. Emekli olup kendi işini kuranların (4/b) aylığından yapılan SGDP kesintisi 2016'da kaldırıldı."),
           ("Ne zaman emekli olacağımı kesin nasıl öğrenirim?", "e-Devlet'teki \"Ne Zaman Emekli Olurum\" hizmeti SGK kayıtlarıyla hesaplar; borçlanma planlıyorsanız SGK il müdürlüğünden yazılı bilgi alın.")]
    out.append(rehber("ne-zaman-emekli-olurum-eyt-sartlari", "Ne Zaman Emekli Olurum? EYT, 1999–2008 ve 2008 Sonrası Emeklilik Şartları", "SSK emeklilik şartları giriş tarihine göre: EYT prim günü basamakları (5.000–5.975), 7.000 gün ve 58/60 yaş, 2008 sonrası 7.200 gün ve kademeli yaş; borçlanma ve örnek hesap.", "⌛",
        "Ne zaman emekli olurum? Giriş tarihine göre emeklilik şartları", "EYT'den 2008 sonrası girişlilere kadar üç dönemin şartları, prim günü basamak tablosu, kademeli yaş ve borçlanma yolları.", govde, faq,
        [("/ne-zaman-emekli-olurum/", "Emeklilik hesaplama"), ("/ne-zaman-emekli-olurum/giris-yilina-gore/", "Giriş yılına göre tablo"), ("/emekli-maasi-hesaplama/", "Emekli maaşı tahmini")]))

    # ===== 4) Kredi =====
    P, oran, n = 400000, 0.034, 24
    r = oran * 1.30; t = taksit(P, r, n); kk = f"{(1+r)**n:.4f}".replace('.', ',')
    vade_rows = []
    for nn in [12, 18, 24]:
        tt = taksit(P, r, nn); vade_rows.append([f"{nn} ay", fmt(tt), fmt(tt*nn), fmt(tt*nn - P)])
    oran_rows = []
    for o in [0.029, 0.034, 0.039]:
        tt = taksit(P, o*1.30, 24); oran_rows.append([pct(o*100), pct(o*130), fmt(tt), fmt(tt*24 - P)])
    govde = card("Bankanın ilan ettiği faiz, ödediğiniz faiz değildir", "<p>İhtiyaç ve taşıt kredilerinde her taksitin faiz kısmı üzerinden <strong>%15 KKDF</strong> (Kaynak Kullanımını Destekleme Fonu) ve <strong>%15 BSMV</strong> (Banka ve Sigorta Muameleleri Vergisi) alınır. Bu yüzden aylık %3,40 ilan edilen faiz, vergilerle %4,42'ye çıkar. Konut kredisi her iki vergiden de muaftır; yani ilan edilen oran aynıysa ihtiyaç kredisinin faiz yükü konut kredisininkinden %30 fazladır.</p>" + rule("Vergili aylık oran = ilan edilen aylık faiz × 1,30 (ihtiyaç, taşıt) · Konut kredisinde × 1,00")) + \
    card("Taksit nasıl hesaplanır?", "<p>Eşit taksitli (anüite) kredide her ay aynı tutar ödenir; taksitin faiz kısmı kalan anapara üzerinden hesaplandığı için başta faiz payı yüksek, sonra anapara payı yüksektir.</p>" + rule("Taksit = Anapara × r × (1 + r)ⁿ ÷ ((1 + r)ⁿ − 1) &nbsp; r: vergili aylık oran, n: ay sayısı") + steps([
        f"400.000 TL ihtiyaç kredisi, aylık %3,40 faiz, 24 ay. Vergili oran: 3,40 × 1,30 = <strong>%4,42</strong> (r = 0,0442).",
        f"(1 + 0,0442)<sup>24</sup> = {kk}",
        f"Taksit = 400.000 × 0,0442 × {kk} ÷ ({kk} − 1) = <strong>{fmt(t)} TL</strong>",
        f"Toplam geri ödeme: {fmt(t)} × 24 = <strong>{fmt(t*n)} TL</strong>; bunun {fmt(t*n-P)} TL'si faiz ve vergi.",
        f"İlk taksitin faizi: 400.000 × 0,034 = 13.600 TL, vergisi 4.080 TL, anaparası {fmt(t-17680)} TL. Son taksitte anapara payı {fmt(t/(1+r))} TL'ye çıkar.",
    ])) + \
    card("Vade uzayınca ne olur? (400.000 TL, aylık %3,40)", tbl(["Vade", "Taksit", "Toplam geri ödeme", "Faiz + vergi"], vade_rows) + "<p>Vade iki katına çıkınca taksit yarıya inmez; toplam maliyet ise neredeyse iki katına çıkar. Taksit gelirinize sığıyorsa en kısa vade her zaman en ucuzudur.</p>") + \
    card("Faiz oranındaki küçük fark ne kadar eder? (400.000 TL, 24 ay)", tbl(["İlan edilen faiz", "Vergili oran", "Taksit", "Faiz + vergi"], oran_rows) + "<p>Aylık yarım puanlık fark 24 ayda on binlerce lira yapar. Bankaları karşılaştırırken yalnızca faizi değil tahsis ücreti (yasal üst sınır kredinin binde 5'i), hayat sigortası ve varsa ekspertiz masrafını da toplayın; bankanın sözleşmede göstermek zorunda olduğu <strong>yıllık maliyet oranı</strong> bu toplamı yansıtır.</p>") + \
    card("Erken kapatma ve ara ödeme", "<p>Krediyi erken kapatırken kalan anapara, o güne kadar işlemiş faiz ve vergisi ödenir; henüz gelmemiş ayların faizi ödenmez. İhtiyaç ve taşıt kredisinde erken kapatma ücreti yoktur. Konut kredisinde kalan vade 36 ayı aşmıyorsa kapatılan anaparanın %1'i, aşıyorsa %2'si kadar erken ödeme ücreti alınabilir (6502 sayılı Kanun m.37). Ara ödeme yaptığınızda ödeme planı yeniden yapılır; taksiti sabit tutup vadeyi kısaltmak toplam maliyeti daha çok düşürür.</p>")
    faq = [("Konut kredisinde neden vergi yok?", "KKDF ve BSMV'den muaf tutulması konut edinmeyi desteklemek için yapılmış yasal bir tercihtir. İlan edilen oran aynıysa ihtiyaç kredisinin aylık faiz yükü vergiler yüzünden %30 fazladır."),
           ("Yıllık faiz aylık faizin 12 katı mı?", "Basit çarpımla 12 katıdır ama bileşik etkiyle gerçek yıllık maliyet daha yüksektir: aylık %3,40 vergili %4,42 → yıllık bileşik yaklaşık %68. Bankaların gösterdiği yıllık maliyet oranı masrafları da içerir."),
           ("Kredi notu taksiti etkiler mi?", "Faiz oranını etkiler; bankalar düşük riskli müşteriye daha düşük oran verir. Aynı tutar ve vadede birkaç bankadan teklif almak en etkili yoldur."),
           ("Hesapladığım taksit bankanınkinden neden birkaç lira farklı?", "Bankalar ilk taksit tarihini, ay uzunluklarını ve kuruş yuvarlamasını farklı uygular. Fark birkaç lirayı geçiyorsa sigorta veya masraf plana eklenmiştir."),
           ("Kredi kartı taksiti ile ihtiyaç kredisi hangisi ucuz?", "Kredi kartında alışveriş faizi genellikle daha yüksektir ve asgari ödeme yapıldığında bileşik işler; aynı tutar için ihtiyaç kredisinin vergili oranı çoğu zaman daha düşüktür. İki oranı vergili hâlleriyle karşılaştırın.")]
    out.append(rehber("kredi-faizi-nasil-hesaplanir", "Kredi Faizi Nasıl Hesaplanır? Taksit, KKDF-BSMV ve Toplam Maliyet", "İhtiyaç, taşıt ve konut kredisinde taksit formülü, KKDF ve BSMV etkisi, 400.000 TL için adım adım hesap, vade ve faiz karşılaştırma tabloları, erken kapatma kuralları.", "🏦",
        "Kredi faizi nasıl hesaplanır?", "İlan edilen faizden taksite giden yol: vergiler, anüite formülü, vade ve oranın toplam maliyete etkisi, erken kapatma.", govde, faq,
        [("/kredi-hesaplama/", "Kredi hesaplama ve karşılaştırma"), ("/mevduat-faizi-hesaplama/", "Mevduat faizi"), ("/enflasyon-hesaplama/", "Alım gücü")]))

    # ===== 5) Kira =====
    govde = card("Yasal tavan: TÜFE on iki aylık ortalaması", "<p>Türk Borçlar Kanunu m.344'e göre konut ve çatılı iş yeri kiralarında yenileme dönemindeki artış, bir önceki kira yılında TÜİK'in açıkladığı <strong>tüketici fiyat endeksindeki on iki aylık ortalamalara göre değişim oranını</strong> geçemez. Sözleşmede daha düşük bir oran yazıyorsa o uygulanır; daha yüksek bir oran yazıyorsa tavanı aşan kısım geçersizdir. Sözleşmede hiç artış maddesi yoksa ev sahibi yine tavanı aşmamak üzere artış isteyebilir; anlaşmazlıkta hâkim belirler.</p>" + rule("Yeni kira = Eski kira × (1 + TÜFE 12 aylık ortalama değişim) · daha düşük sözleşme oranı varsa o")) + \
    card("Hangi ayın oranı kullanılır?", "<p>Yenileme ayından <strong>bir önceki ayın</strong> TÜİK bülteninde yer alan \"on iki aylık ortalamalara göre değişim\" oranı kullanılır. Örneğin 1 Aralık 2026'da yenilenen sözleşmede 3 Aralık'ta açıklanan Kasım 2026 bülteni esastır: <strong>%31,13</strong>. Ocak 2027 yenilemeleri için Aralık verisi 4 Ocak 2027'de açıklanacaktır.</p>" + steps([
        "Sözleşmenin başlangıç ayını bulun; yenileme her yıl aynı ayda olur.",
        "Yenileme ayından önceki ayın TÜİK TÜFE bülteninde \"on iki aylık ortalamalara göre\" satırına bakın (yıllık enflasyon satırı değil).",
        "Sözleşmedeki oranla karşılaştırın; düşük olanı uygulayın.",
        "Örnek: 20.000 TL kira, Aralık 2026 yenilemesi: 20.000 × 1,3113 = <strong>26.226 TL</strong>.",
    ])) + \
    card("%25 tavanı bitti, ne değişti?", "<p>11 Haziran 2022 – 1 Temmuz 2024 arasında yenilenen konut kiralarında artış %25 ile sınırlandırılmıştı. 2 Temmuz 2024'ten itibaren bu sınır kalktı ve tekrar TÜFE on iki aylık ortalaması uygulanıyor. %25 döneminde düşük kalan kiralar için ev sahibi yalnızca bu tavanla artış isteyebilir; aradaki farkı tek seferde kapatma hakkı yoktur, ancak beş yılı dolan sözleşmelerde kira tespit davası açabilir.</p>") + \
    card("Beş yıl sonra: kira tespit davası", "<p>Sözleşmenin beşinci yılından sonra taraflardan her biri, emsal kiralar, taşınmazın durumu ve TÜFE dikkate alınarak hâkimden yeni kira belirlenmesini isteyebilir (TBK m.344/3). Bu davada tavan uygulanmaz; mahkeme \"hakkaniyete uygun\" bir bedel belirler ve genellikle emsalin biraz altında kalır. Dava, yeni kira dönemine en geç 30 gün kala açılır veya bildirim yapılırsa o dönemden itibaren geçerli olur.</p>") + \
    card("Sık yapılan hatalar", tbl(["Hata", "Doğrusu"], [
        ["Yıllık enflasyonla artırmak", "On iki aylık ortalama kullanılır; 2026'da ortalama yıllık enflasyondan birkaç puan farklıdır"],
        ["Sözleşmedeki \"TEFE-TÜFE ortalaması\" veya ÜFE oranını tavanın üstünde uygulamak", "Hangi oran yazarsa yazsın sonuç TÜFE 12 aylık ortalamasını aşamaz"],
        ["Yenileme ayının kendi verisini beklemek", "Bir önceki ayın bülteni esastır"],
        ["Artışı bildirmeden kiracıdan istemek", "Bildirim şart değildir ama yazılı bildirim ispat kolaylığı sağlar; artış yenileme tarihinden itibaren geçerlidir"],
        ["Depozitoyu artırmak", "Depozito en fazla üç aylık kira olabilir ve artış dönemlerinde yeniden istenemez"],
    ]))
    faq = [("Ev sahibi tavandan fazla artış isterse?", "Tavanı aşan kısım geçersizdir; kiracı yasal orana göre hesapladığı kirayı ödeyerek sözleşmeyi sürdürür. Fazla ödenen tutar geri istenebilir."),
           ("Kira sözleşmem sözlü, artış nasıl olur?", "Sözlü sözleşmelerde de TBK m.344 uygulanır; yenileme ayı fiilen taşınma tarihidir."),
           ("İş yeri kiralarında da aynı tavan geçerli mi?", "Evet, çatılı iş yerleri için de TÜFE on iki aylık ortalaması tavandır. Yalnızca tacirler arası bazı sözleşmelerde farklı düzenlemeler 2020'den beri yürürlükte değildir; genel kural aynıdır."),
           ("Dövizle kira sözleşmesi yapılabilir mi?", "Türkiye'de yerleşik kişiler arasında konut ve iş yeri kiraları dövizle belirlenemez (istisnalar hariç); artış da TL üzerinden ve tavana tabi olur."),
           ("Kirayı ödemezsem ne olur?", "Bir kira yılı içinde iki haklı ihtar veya 30 günlük ödeme ihtarına uyulmaması tahliye nedenidir; artış tartışması varsa yasal orana göre hesapladığınız kirayı zamanında ödeyin.")]
    out.append(rehber("kira-artis-orani-nasil-belirlenir", "Kira Artış Oranı Nasıl Belirlenir? TÜFE 12 Aylık Ortalama ve Yasal Tavan", "Kira artışında yasal tavan TÜFE on iki aylık ortalamasıdır: hangi ayın verisi kullanılır, sözleşmedeki oran, %25 tavanının bitişi, 5 yıl sonrası kira tespit davası ve örnek hesap.", "🏠",
        "Kira artış oranı nasıl belirlenir?", "Yasal tavan nedir, hangi ayın TÜİK verisi esas alınır, sözleşmede farklı oran yazıyorsa ne olur ve beş yıl sonra kira nasıl belirlenir.", govde, faq,
        [("/kira-artis-hesaplama/", "Kira artış hesaplama"), ("/kira-artis-hesaplama/aralik-2026-kira-artis-orani/", "Aralık 2026 oranı"), ("/kira-artis-hesaplama/ocak-2027-kira-artis-orani/", "Ocak 2027 oranı")]))

    # ===== 6) İşsizlik maaşı =====
    govde = card("Kimler işsizlik maaşı alabilir?", "<p>İşsizlik ödeneği, 4447 sayılı Kanun'a göre <strong>kendi istek ve kusuru dışında</strong> işsiz kalan sigortalılara İŞKUR tarafından ödenir. Üç şart birlikte aranır:</p>" + tbl(["Şart", "Açıklama"], [
        ["Fesih nedeni", "İşveren feshi (04), belirli süreli sözleşmenin bitmesi (05), toplu çıkarma (15), iş yerinin kapanması (17), işçinin haklı nedenle feshi gibi kodlar hak doğurur. İstifa (03) ve işverenin ahlak-iyi niyet kurallarına aykırılık nedeniyle feshi (42–50 kodları) hak doğurmaz."],
        ["Son 120 gün", "İşten ayrılmadan önceki son 120 gün hizmet akdine tabi olmak (bu sürede ücretsiz izin, rapor gibi kesintiler artık hakkı düşürmez)."],
        ["Son 3 yılda prim", "Son üç yılda en az 600 gün işsizlik sigortası primi ödenmiş olması."],
    ]) + "<p>Başvuru, fesihten itibaren <strong>30 gün</strong> içinde e-Devlet veya İŞKUR'a yapılır; geç başvuruda gecikilen günler ödenmez. Emekli aylığı alanlar ve kendi isteğiyle ayrılanlar ödenek alamaz.</p>") + \
    card("Ne kadar süre, ne kadar tutar?", tbl(["Son 3 yılda prim günü", "Ödenek süresi"], [["600 – 899 gün", "180 gün (6 ay)"], ["900 – 1.079 gün", "240 gün (8 ay)"], ["1.080 gün ve üzeri", "300 gün (10 ay)"]]) + "<p>Aylık ödenek, son dört ayın prime esas <strong>brüt</strong> kazanç ortalamasının <strong>%40</strong>'ıdır; brüt asgari ücretin %80'ini (2027'de 34.372,80 TL) geçemez. Ödenekten yalnızca damga vergisi (‰7,59) kesilir.</p>" + rule("Aylık ödenek = son 4 ay brüt ortalaması × 0,40 (en çok 34.372,80 TL) · Net = brüt × 0,99241") + tbl(["Son 4 ay brüt ortalaması", "Brüt ödenek", "Net ödenek"], [
        ["42.966 TL (asgari)", "17.186,40", "<strong>17.055,96</strong>"], ["50.000 TL", "20.000,00", "<strong>19.848,20</strong>"], ["85.932 TL ve üstü", "34.372,80 (tavan)", "<strong>34.111,91</strong>"]])) + \
    card("Adım adım örnek", steps([
        "Son dört ay brüt ücretleri 48.000, 50.000, 50.000, 52.000 TL → ortalama 50.000 TL.",
        "Ödenek: 50.000 × %40 = 20.000 TL; tavan 34.372,80 TL'nin altında, uygulanır.",
        "Damga vergisi: 20.000 × ‰7,59 = 151,80 TL → net <strong>19.848,20 TL</strong>.",
        "Son üç yılda 950 gün primi var → 240 gün (8 ay) ödenek; toplam yaklaşık 158.786 TL.",
    ])) + \
    card("Ödeme ve diğer haklar", "<p>Ödenek her ayın 5'inde, bildirilen banka hesabına veya PTT'ye yatırılır; ilk ödeme başvuruyu izleyen ayın sonunu bulabilir. Ödenek süresince genel sağlık sigortası primleri İŞKUR tarafından ödenir, aile bireyleri de sağlık hizmetinden yararlanır. Yeni işe girince ödenek kesilir; ödenek bitmeden işe girip tekrar işsiz kalanlar kalan süreyi sonradan alabilir. İŞKUR'un çağırdığı işi veya kursu haklı neden olmadan reddetmek ödeneği kestirir. Kıdem tazminatı ve işsizlik ödeneği birbirini engellemez.</p>")
    faq = [("İstifa edersem işsizlik maaşı alabilir miyim?", "Kural olarak hayır. Ancak ücretin ödenmemesi, mobbing gibi haklı bir nedenle feshederseniz (SGK çıkış kodu buna uygun olmalı) hak doğar; kod yanlış girildiyse düzeltilmesini isteyin. Evlilik nedeniyle ayrılmak (kod 13) kıdem tazminatı hakkı verir ama işsizlik maaşı hakkı vermez. Askerlik için ayrılanlar, terhisten sonraki 30 gün içinde durumlarını İŞKUR'a sormalıdır."),
           ("Fesih kodu ne demek?", "İşverenin SGK işten ayrılış bildirgesine yazdığı iki haneli neden kodudur. 04, 05, 15, 17 gibi kodlar ödenek hakkı verir; 03 (istifa) ve 42–50 (işçinin kusuru) vermez. Kodunuzu e-Devlet'ten görebilirsiniz."),
           ("Son 120 günde rapor veya ücretsiz izin varsa?", "2019'dan beri son 120 günün \"kesintisiz\" olması aranmıyor; hizmet akdinin devam etmesi yeterlidir."),
           ("Ödenek alırken part-time çalışabilir miyim?", "Sigortalı çalışma başlarsa ödenek kesilir. Çalışma bitince kalan günler için yeniden başvurulabilir."),
           ("Emekli olup işten ayrılan işsizlik maaşı alır mı?", "Hayır; yaşlılık aylığı alanlar ödenek kapsamı dışındadır. Yaş dışındaki şartları tamamlayıp SGK yazısıyla ayrılanlar (kod 14) da kıdem tazminatı alır ama işsizlik maaşı alamaz; çünkü bu ayrılış kendi isteğiyle sayılır.")]
    out.append(rehber("issizlik-maasi-sartlari-ne-kadar", "İşsizlik Maaşı Şartları, Süresi ve Tutarı (2027)", "İşsizlik ödeneği kimlere verilir: fesih kodları, son 120 gün ve 600 gün şartı, 180/240/300 gün süreler, %40 hesabı ve 34.372,80 TL tavan; 50.000 TL için adım adım örnek.", "🧾",
        "İşsizlik maaşı şartları, süresi ve tutarı", "Hangi fesihlerde hak doğar, kaç ay ve ne kadar ödenir, başvuru süresi ve örnek hesap.", govde, faq,
        [("/issizlik-maasi-hesaplama/", "İşsizlik maaşı hesaplama"), ("/kidem-tazminati-hesaplama/", "Kıdem tazminatı"), ("/yillik-izin-hesaplama/", "Yıllık izin")]))
    return out

def rehber_sayfalari(page, SITE):
    urls = []
    for slug, title, desc, body in yazilar():
        page(f"rehber/{slug}", title, desc, body + article_ld(SITE, slug, title, desc), "rehber")
        urls.append(f"{SITE}/rehber/{slug}/")
    kartlar = "".join(f'<a class="arac" href="/rehber/{s}/"><div class="ikon">{i}</div><h3>{t.split("?")[0] + ("?" if "?" in t else "")}</h3><p>{d}</p></a>' for s, t, d, i in REHBERLER)
    page("rehber", "Rehber: Maaş, Kıdem, Emeklilik, Kredi, Kira ve İşsizlik Maaşı Nasıl Hesaplanır?", "Çalışma hayatı ve kişisel finans rehberleri: brütten nete maaş, kıdem tazminatı şartları, emeklilik dönemleri, kredi faizi, kira artış tavanı ve işsizlik maaşı; adım adım örneklerle.",
         f"""<h1>Rehber</h1><p class="sub">Araçların arkasındaki kuralları adım adım anlatan yazılar. Her yazı güncel yasal oranlarla hazırlanır ve ilgili araca bağlanır.</p>
<div class="araclar">{kartlar}</div>""", "rehber")
    urls.append(f"{SITE}/rehber/")
    return urls
