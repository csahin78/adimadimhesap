"""Kredi (tutara göre) ve mevduat (tutara göre) otomatik sayfaları. build.py çağırır."""
import json, re
from sayfalar import fmt, fmt0, pct

BTN = 'style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none"'
def taksit(P, r, n): return P * r * (1 + r) ** n / ((1 + r) ** n - 1)
def tbl(head, rows):
    return '<div class="scroll"><table><thead><tr>' + "".join(f"<th{' class=n' if i else ''}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"
def faq_html(items):
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return '<section class="card"><h2>Sık sorulanlar</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</section>" + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
def ltr(s): return s.replace("İ", "i").replace("I", "ı").lower()
def tl(n): return fmt0(n).replace(".", "") if False else fmt0(n)
def kisa(n): return f"{n//1000000} milyon" if n % 1000000 == 0 else f"{n//1000} bin"

# ---------------- Kredi ----------------
KREDI = {  # tür: (ad, slug parçası, vergi çarpanı, tutarlar, vadeler, faizler, örnek faiz, örnek vade)
 "ihtiyac": ("İhtiyaç", "ihtiyac-kredisi", 1.30, [50000, 100000, 150000, 200000, 250000, 300000, 400000, 500000, 750000, 1000000], [6, 12, 18, 24, 36], [2.5, 3.0, 3.5, 4.0], 3.0, 24),
 "konut":   ("Konut", "konut-kredisi", 1.00, [1000000, 1500000, 2000000, 3000000, 5000000], [60, 84, 120], [1.5, 2.0, 2.5, 3.0], 2.5, 120),
 "tasit":   ("Taşıt", "tasit-kredisi", 1.30, [300000, 500000, 750000, 1000000, 1500000], [12, 24, 36, 48], [2.5, 3.0, 3.5, 4.0], 3.0, 36),
}

def kredi_sayfalari(page, SITE):
    urls = []
    for tur, (ad, sp, k, tutarlar, vadeler, faizler, of, ov) in KREDI.items():
        tum_vadeler = vadeler
        for P in tutarlar:
            # BDDK 11620 (17.12.2026): genel vade sınırı 250.000 TL'ye kadar 36 ay, üzeri 24 ay
            sinir = (36 if P <= 250000 else 24) if tur == "ihtiyac" else None
            vadeler = [v for v in tum_vadeler if not sinir or v <= sinir]
            slug = f"kredi-hesaplama/{P}-tl-{sp}-taksiti"
            rows = []
            for n in vadeler:
                r = [f"{n} ay"]
                for f in faizler:
                    t = taksit(P, f / 100 * k, n); r.append(f"<strong>{fmt(t)}</strong><br><span class='small'>toplam {fmt0(t*n)}</span>")
                rows.append(r)
            r0 = of / 100 * k; t0 = taksit(P, r0, ov); kk = f"{(1+r0)**ov:.4f}".replace(".", ",")
            vergi = "" if k == 1 else f" Vergili oran: {pct(of)} × 1,30 = <strong>{pct(of*k)}</strong> (KKDF %15 + BSMV %15)."
            body = f"""<h1>{fmt0(P)} TL {ltr(ad)} kredisi taksiti ne kadar?</h1>
<p class="sub">{fmt0(P)} TL {ltr(ad)} kredisinin aylık taksiti vadeye ve faize göre aşağıdaki tabloda{"; KKDF ve BSMV dahildir" if k > 1 else "; konut kredisinde KKDF ve BSMV yoktur"}. Oranlar bankadan bankaya değiştiği için dört farklı faiz seviyesi verilmiştir; kendi oranınızı araçta deneyin.</p>
<section class="card"><h2>Vade ve aylık faize göre taksit (TL)</h2>
{tbl(["Vade"] + [f"Aylık {pct(f)}" for f in faizler], rows)}
<p class="small">Taksit = anapara × r × (1+r)ⁿ ÷ ((1+r)ⁿ − 1); r vergili aylık oran, n ay sayısı. Tahsis ücreti (en çok kredinin binde 5'i) ve sigorta dahil değildir.</p>
<p><a {BTN} href="/kredi-hesaplama/?tutar={P}&tur={tur}&vade={ov}&faiz={of}">Kendi oranımla hesapla ve ödeme planını gör</a></p></section>
<section class="card"><h2>Örnek: {fmt0(P)} TL, {ov} ay, aylık {pct(of)}</h2><ol class="steps">
<li>{"Vergili oran: " + pct(of) + " × 1,30 = <strong>" + pct(of*k) + "</strong> (KKDF %15 + BSMV %15)." if k > 1 else "Konut kredisinde KKDF ve BSMV olmadığı için oran " + pct(of) + " olarak kalır."}</li>
<li>(1 + {str(round(r0,5)).replace('.', ',')})<sup>{ov}</sup> = {kk}.</li>
<li>Taksit: {fmt0(P)} × {str(round(r0,5)).replace('.', ',')} × {kk} ÷ ({kk} − 1) = <strong>{fmt(t0)} TL</strong>.</li>
<li>Toplam geri ödeme {fmt(t0*ov)} TL; bunun <strong>{fmt(t0*ov-P)} TL</strong>'si faiz{"" if k == 1 else " ve vergi"}.</li>
<li>İlk taksitin {fmt(P*of/100*k)} TL'si faiz{"" if k == 1 else "+vergi"}, {fmt(t0-P*of/100*k)} TL'si anaparadır; aylar ilerledikçe anapara payı artar.</li></ol></section>
{faq([
 (f"{fmt0(P)} TL {ltr(ad)} kredisi için gelir şartı var mı?", "Yasal bir gelir şartı yoktur; bankalar genellikle taksitin net gelirin %50'sini aşmamasını ister. " + f"{ov} ay vadede {pct(of)} faizle taksit {fmt(t0)} TL olduğundan yaklaşık {fmt0(t0*2)} TL net gelir beklenir."),
 ("Taksit tutarı neden bankanın hesabından farklı?", "Bankalar ilk taksit tarihini ve ay uzunluklarını farklı uygular, tahsis ücreti ve sigortayı plana ekleyebilir; fark genellikle küçüktür. Kesin tutar için bankanın ödeme planını isteyin."),
 ("Vade uzatınca toplam maliyet ne kadar artar?", f"Aynı faizle vade iki katına çıktığında taksit yarıya inmez, toplam faiz neredeyse iki katına çıkar. Yukarıdaki tabloda aynı sütunda satırları karşılaştırın."),
 *([(f"{fmt0(P)} TL ihtiyaç kredisi en fazla kaç ay vadeli olur?", f"En fazla {sinir} ay. BDDK'nın 17 Aralık 2026 tarihli kararıyla 250.000 TL ve altında 36 ay, 250.000 TL'nin üzerinde 24 ay sınırı uygulanıyor.")] if sinir else []),
 ("Erken kapatabilir miyim?", "Evet; kalan anapara ve işlemiş faiz ödenir. " + ("Konut kredisinde kalan vade 36 ayı aşmıyorsa %1, aşıyorsa %2 erken kapatma ücreti alınabilir." if tur == "konut" else "İhtiyaç ve taşıt kredilerinde erken kapatma ücreti yoktur.")),
])}
<section class="card"><h2>Diğer tutarlar</h2><p>{' · '.join(f"<a href='/kredi-hesaplama/{x}-tl-{sp}-taksiti/'>{fmt0(x)} TL</a>" for x in tutarlar if x != P)}</p><p><a href="/kredi-hesaplama/">Kredi hesaplama aracı</a> · <a href="/rehber/kredi-faizi-nasil-hesaplanir/">Kredi faizi nasıl hesaplanır?</a>{' · <a href="/mtv-hesaplama/">Araba vergisi (MTV) hesaplama</a>' if tur == "tasit" else ""}</p></section>"""
            page(slug, f"{fmt0(P)} TL {ad} Kredisi Taksiti Ne Kadar? ({', '.join(str(v) for v in vadeler)} Ay)",
                 f"{fmt0(P)} TL {ltr(ad)} kredisi taksiti: {', '.join(str(v) for v in vadeler)} ay vade ve {pct(faizler[0])}–{pct(faizler[-1])} aylık faiz için {'KKDF-BSMV dahil ' if k > 1 else ''}aylık taksit ve toplam geri ödeme tablosu, adım adım örnek.", body, "kredi-hesaplama")
            urls.append(f"{SITE}/{slug}/")
    return urls

# ---------------- Mevduat ----------------
MEV_TUTAR = [50000, 100000, 200000, 250000, 500000, 1000000, 2000000, 5000000]
MEV_GUN = [32, 45, 92, 181, 366]
MEV_FAIZ = [35, 40, 45, 50]
def stopaj(g): return 0.175 if g <= 180 else 0.15 if g <= 365 else 0.10

def mevduat_sayfalari(page, SITE):
    urls = []
    for P in MEV_TUTAR:
        slug = f"mevduat-faizi-hesaplama/{P}-tl-mevduat-faizi-ne-kadar"
        rows = []
        for g in MEV_GUN:
            r = [f"{g} gün <span class='small'>(stopaj {pct(stopaj(g)*100)})</span>"]
            for f in MEV_FAIZ:
                brut = P * f / 100 * g / 365; net = brut * (1 - stopaj(g))
                r.append(f"<strong>{fmt(net)}</strong><br><span class='small'>brüt {fmt0(brut)}</span>")
            rows.append(r)
        g0, f0 = 32, 40; brut0 = P * f0 / 100 * g0 / 365; net0 = brut0 * (1 - stopaj(g0))
        yillik = P * ((1 + f0/100*32/365*(1-0.175)) ** (365/32) - 1)
        body = f"""<h1>{fmt0(P)} TL mevduat faizi ne kadar?</h1>
<p class="sub">{fmt0(P)} TL vadeli TL mevduatın vade sonunda getireceği <strong>net faiz</strong> (stopaj düşülmüş), vade ve yıllık brüt faize göre aşağıda. Bankaların ilan ettiği oran yıllıktır; faiz vadedeki gün sayısına oranlanır.</p>
<section class="card"><h2>Vade ve yıllık faize göre net getiri (TL)</h2>
{tbl(["Vade"] + [f"Yıllık %{f}" for f in MEV_FAIZ], rows)}
<p class="small">Brüt faiz = anapara × yıllık faiz × gün ÷ 365; stopaj 6 aya kadar %17,5, 1 yıla kadar %15, 1 yıldan uzun %10. Döviz hesaplarında stopaj %25, altında %15'tir.</p>
<p><a {BTN} href="/mevduat-faizi-hesaplama/?tutar={P}&faiz=40&gun=32">Kendi oranımla hesapla ve teklifleri karşılaştır</a></p></section>
<section class="card"><h2>Örnek: {fmt0(P)} TL, 32 gün, yıllık %40</h2><ol class="steps">
<li>Brüt faiz: {fmt0(P)} × 0,40 × 32 ÷ 365 = <strong>{fmt(brut0)} TL</strong>.</li>
<li>Stopaj (32 gün ≤ 6 ay → %17,5): {fmt(brut0)} × 0,175 = {fmt(brut0*0.175)} TL.</li>
<li>Net faiz: {fmt(brut0)} − {fmt(brut0*0.175)} = <strong>{fmt(net0)} TL</strong>; vade sonunda hesapta {fmt(P+net0)} TL.</li>
<li>Her 32 günde aynı oranla yenilenirse bir yılda bileşik net getiri yaklaşık <strong>{fmt(yillik)} TL</strong> olur ({pct(yillik/P*100)}).</li></ol></section>
{faq([
 (f"{fmt0(P)} TL'yi hangi vadede bağlamalıyım?", "Kısa vade (32 gün) esneklik ve yüksek \"hoş geldin\" oranı sağlar ama stopajı %17,5'tir; 6 ayı aşan vadede stopaj %15'e, 1 yılı aşanda %10'a düşer. Faiz oranları düşme eğilimindeyse uzun vade oranı kilitler."),
 ("Net getiri enflasyonu karşılıyor mu?", "Yıllık net getiriyi yıllık enflasyonla karşılaştırın; net faiz enflasyonun altındaysa reel kayıp vardır. Mevduat aracındaki \"enflasyon beklentisi\" alanı reel getiriyi hesaplar."),
 ("Faiz gelirim için beyanname vermem gerekir mi?", "Hayır; stopaj nihai vergidir, banka keser ve yatırır."),
 ("Vadeyi bozarsam faiz alır mıyım?", "Çoğu banka vade bozulursa o dönem için faiz ödemez. Parayı bölerek birden fazla hesapta bağlamak ihtiyaç hâlinde yalnızca bir parçanın faizini kaybettirir."),
])}
<section class="card"><h2>Diğer tutarlar</h2><p>{' · '.join(f"<a href='/mevduat-faizi-hesaplama/{x}-tl-mevduat-faizi-ne-kadar/'>{fmt0(x)} TL</a>" for x in MEV_TUTAR if x != P)}</p><p><a href="/mevduat-faizi-hesaplama/">Mevduat faizi hesaplama aracı</a></p></section>"""
        page(slug, f"{fmt0(P)} TL Mevduat Faizi Ne Kadar? 32, 45, 92 Gün ve 1 Yıl Net Getiri (2026)",
             f"{fmt0(P)} TL vadeli mevduatın 32, 45, 92, 181 ve 366 günde yıllık %35–%50 faizle stopaj düşülmüş net getirisi; adım adım örnek ve yıllık bileşik getiri.", body, "mevduat-faizi-hesaplama")
        urls.append(f"{SITE}/{slug}/")
    return urls

def faq(items): return faq_html(items)
