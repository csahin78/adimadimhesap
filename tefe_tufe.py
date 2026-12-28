"""/tefe-tufe-oranlari/ sayfası ve Ocak kira tavanı senaryoları.

Her ay TÜİK bülteni çıkınca: VERI'nin sonuna yeni satırı ekle, SIRADAKI'yi bir sonraki aya çevir.
Sayfa başlığı, tablolar, senaryolar ve kira sayfasındaki tahmin kendiliğinden yenilenir."""
from sayfalar import fmt, fmt0, pct
from ekler import sonek

# [ay, TÜFE: aylık, yıllık, 12 aylık ort., Yİ-ÜFE: aylık, yıllık, 12 aylık ort.]  (TÜİK bültenleri)
VERI = [
 ("Aralık 2025", 0.89, 30.89, 34.88, 0.75, 27.67, 25.36), ("Ocak 2026",    4.84, 30.65, 33.98, 2.67, 27.17, 25.39),
 ("Şubat 2026",  2.96, 31.53, 33.39, 2.43, 27.56, 25.60), ("Mart 2026",    1.94, 30.87, 32.82, 2.30, 28.08, 25.98),
 ("Nisan 2026",  4.18, 32.37, 32.43, 3.17, 28.59, 26.48), ("Mayıs 2026",   1.71, 32.61, 32.24, 2.75, 28.93, 26.96),
 ("Haziran 2026",0.99, 32.11, 32.03, 1.80, 28.09, 27.26), ("Temmuz 2026",  1.78, 31.75, 31.90, 1.52, 27.83, 27.54),
 ("Ağustos 2026",1.84, 31.51, 31.79, 2.57, 27.95, 27.76), ("Eylül 2026",   1.84, 29.73, 31.49, 2.07, 27.38, 27.81),
 ("Ekim 2026",   2.58, 29.77, 31.23, 1.65, 27.41, 27.83), ("Kasım 2026",   1.11, 30.08, 31.13, 1.31, 28.00, 27.89),
]
SON_BULTEN = "3 Aralık 2026"
SIRADAKI = ("Aralık 2026", "4 Ocak 2027 Pazartesi günü saat 10.00", "Ocak 2027")   # (veri ayı, açıklanacağı an, kullanılacağı kira ayı)
SLUG = "tefe-tufe-oranlari"
AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"]

def sonraki(ay):
    a, y = ay.split(); i = AYLAR.index(a)
    return f"{AYLAR[(i+1) % 12]} {int(y) + (i == 11)}"

def senaryo(x):
    """Sıradaki ayın aylık TÜFE'si %x olursa (yıllık TÜFE, 12 aylık ortalama). Endeks aylık ve yıllık oranlardan yeniden kurulur."""
    L = VERI[-12:]; e = 100.0; idx = [e]
    for r in L[1:]: e *= 1 + r[1] / 100; idx.append(e)
    yeni = idx[-1] * (1 + x / 100)
    gecen = [i / (1 + r[2] / 100) for i, r in zip(idx, L)]           # bir yıl önceki aynı aylar
    return (yeni / idx[0] - 1) * 100, (sum(idx[1:]) + yeni) / (sum(gecen[1:]) + idx[0]) * 100 - 100

def tablo(bas, satir):
    # .dar: telefonda son sütun kesilmesin
    return ('<style>.dar th,.dar td{padding:8px 5px;font-size:.92rem}</style><div class="scroll dar"><table><thead><tr>' + "".join(f"<th{' class=n' if i else ''}>{h}</th>" for i, h in enumerate(bas)) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in satir) + "</tbody></table></div>")

def kira_slug(ay):
    return ay.lower().replace("ı", "i").replace("ş", "s").replace("ğ", "g").replace("ü", "u").replace("i̇", "i").replace(" ", "-")

def senaryo_tablosu(kira=20000, xs=(0.5, 1.0, 1.5, 2.0, 2.5)):
    v, _, k = SIRADAKI; sat = []
    for x in xs:
        y, o = senaryo(x); o = round(o, 2)
        sat.append([pct(x), pct(y), f"<strong>{pct(o)}</strong>", fmt0(round(kira * (1 + o / 100)))])
    return tablo([f"{v.split()[0]} TÜFE", "Yıllık", "Kira tavanı", f"{kira//1000} bin TL"], sat)

def bant(a=0.8, b=2.0): return pct(round(senaryo(a)[1], 2)), pct(round(senaryo(b)[1], 2))

def tefe_tufe_sayfasi(page, SITE):
    ay, ta, ty, t12, ua, uy, u12 = VERI[-1]; kul = sonraki(ay); ort = round((t12 + u12) / 2, 2)
    v, an, k = SIRADAKI
    kadar = lambda s, t: f"{s}'{sonek(s, t)}"
    ad = lambda a: f"<a href='/kira-artis-hesaplama/{kira_slug(sonraki(a))}-kira-artis-orani/'>{sonraki(a)}</a>"
    faq = [
     (f"{kul} TEFE-TÜFE oranı ne kadar?", f"{kadar(kul, 'de')} kullanılan son resmî oranlar {ay} verisidir: 12 aylık ortalamaya göre TÜFE {pct(t12)}, Yİ-ÜFE {pct(u12)}. İkisinin ortalaması {pct(ort)}. {v} ayının kendi verisi {an}'da açıklanacak."),
     ("Kira artışında TEFE mi TÜFE mi kullanılır?", f"TÜFE. Konut ve çatılı iş yerlerinde yasal tavan TÜFE'nin 12 aylık ortalamasıdır (Türk Borçlar Kanunu m. 344). Sözleşmede \"TEFE-TÜFE ortalaması\" yazıyorsa ve bu oran daha düşükse o uygulanır; {kul} için ortalama {pct(ort)}, yasal tavan {pct(t12)}."),
     ("Yıllık TÜFE ile 12 aylık ortalama neden farklı?", f"Yıllık TÜFE yalnızca bir ayı geçen yılın aynı ayıyla karşılaştırır ({pct(ty)}). 12 aylık ortalama son 12 ayın ortalamasını önceki 12 ayın ortalamasıyla karşılaştırır ({pct(t12)}) ve daha yavaş değişir."),
     ("TEFE hâlâ açıklanıyor mu?", "Hayır. TEFE'nin yerini 2005'te ÜFE, 2014'te Yİ-ÜFE (Yurt İçi Üretici Fiyat Endeksi) aldı. Günlük dilde ve eski sözleşmelerde \"TEFE\" denince Yİ-ÜFE anlaşılır."),
     (f"{k} kira artışı ne zaman belli olacak?", f"{an}'da, TÜİK {v} verisini açıkladığında. Aylık enflasyon %0,8–2 aralığında gelirse tavan yaklaşık {bant()[0]} ile {bant()[1]} arasında olur."),
    ]
    import json, re
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]}
    btn = 'style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none"'
    body = f"""<h1>TEFE-TÜFE oranları: {kul}</h1>
<p class="sub">{kadar(kul, 'de')} geçerli son resmî veri, TÜİK'in {SON_BULTEN}'da açıkladığı <strong>{ay}</strong> oranlarıdır. Kira artışında kullanılan TÜFE 12 aylık ortalaması <strong>{pct(t12)}</strong>, Yİ-ÜFE (eski adıyla TEFE) 12 aylık ortalaması <strong>{pct(u12)}</strong>.</p>
<div class="rule" style="border-left:4px solid var(--accent)"><strong>Sıradaki veri:</strong> {v} TEFE-TÜFE oranları {an}'da açıklanacak. Bu sayfa o gün güncellenir.</div>
<section class="card"><h2>Son açıklanan oranlar ({ay})</h2>
{tablo(["Değişim", "TÜFE", "ÜFE (TEFE)"], [["Aylık", pct(ta), pct(ua)], ["Yılbaşından beri", pct(YILBASI[0]), pct(YILBASI[1])], ["Yıllık", pct(ty), pct(uy)], ["<strong>12 aylık ortalama</strong>", f"<strong>{pct(t12)}</strong>", f"<strong>{pct(u12)}</strong>"]])}
<p>TEFE-TÜFE ortalaması: ({pct(t12)} + {pct(u12)}) ÷ 2 = <strong>{pct(ort)}</strong>.</p></section>
<section class="card"><h2>Kira artışında hangi oran kullanılır?</h2>
<p>Konut ve çatılı iş yeri kiralarında yasal tavan <strong>TÜFE 12 aylık ortalamasıdır</strong>. {kadar(kul, 'de')} yenilenen 20.000 TL'lik kira en fazla 20.000 × {f"{1 + t12/100:.4f}".replace('.', ',')} = <strong>{fmt(20000 * (1 + t12/100))} TL</strong> olur. Yıllık TÜFE ({pct(ty)}) veya Yİ-ÜFE tavan olarak kullanılmaz.</p>
<p><a {btn} href="/kira-artis-hesaplama/">Kendi kiramla hesapla</a></p></section>
<section class="card"><h2>{k} kira tavanı kaç olur?</h2>
<p>{v} TÜFE'si henüz açıklanmadı. 12 aylık ortalama yavaş değiştiği için sonuç {v.split()[0]} enflasyonuna çok az bağlıdır. Son sütun, bugün 20.000 TL olan kiranın yeni tutarıdır:</p>
{senaryo_tablosu()}
<p class="small">TÜİK'in aylık ve yıllık oranlarından endeksi yeniden kurarak hesapladık; yuvarlama yüzünden kesin oran 0,01–0,02 puan farklı çıkabilir. Aynı yöntem {ay} için {pct(t12)} sonucunu verir.</p></section>
<section class="card"><h2>Son 12 ayın TÜFE oranları</h2>
{tablo(["Veri ayı", "Aylık", "Yıllık", "12 ay ort."], [[r[0], pct(r[1]), pct(r[2]), f"<strong>{pct(r[3])}</strong>"] for r in reversed(VERI[-12:])])}
<p>Her ayın 12 aylık ortalaması, bir sonraki ay yenilenen kiralarda tavandır: {" · ".join(ad(r[0]) for r in reversed(VERI[-6:]))}.</p></section>
<section class="card"><h2>Son 12 ayın Yİ-ÜFE (TEFE) oranları</h2>
{tablo(["Veri ayı", "Aylık", "Yıllık", "12 ay ort."], [[r[0], pct(r[4]), pct(r[5]), f"<strong>{pct(r[6])}</strong>"] for r in reversed(VERI[-12:])])}</section>
<section class="card"><h2>Sık sorulanlar</h2>{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)}</section>
<section class="card"><h2>İlgili sayfalar</h2><p><a href="/kira-artis-hesaplama/">Kira artış hesaplama</a> · <a href="/kira-artis-hesaplama/{kira_slug(k)}-kira-artis-orani/">{k} kira artış oranı</a> · <a href="/rehber/kira-artis-orani-nasil-belirlenir/">Kira artış oranı nasıl belirlenir?</a> · <a href="/enflasyon-hesaplama/">Paranın alım gücü</a> · <a href="/ocak-2027-emekli-zammi/">Ocak 2027 emekli zammı</a></p></section>
<p class="small">Kaynak: TÜİK Tüketici Fiyat Endeksi ve Yurt İçi Üretici Fiyat Endeksi bültenleri. Bilgilendirme amaçlıdır. Son güncelleme: 28.12.2026.</p>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""
    page(SLUG, f"TEFE-TÜFE Oranları {kul}: TÜFE {pct(t12)}, ÜFE {pct(u12)}",
         f"{kadar(kul, 'de')} geçerli TEFE-TÜFE: 12 aylık ortalama TÜFE {pct(t12)} (kira tavanı), Yİ-ÜFE {pct(u12)}, ortalama {pct(ort)}. Son 12 ay tablosu ve {k} kira tahmini.",
         body, "kira-artis-hesaplama")
    return [f"{SITE}/{SLUG}/"]

YILBASI = (28.94, 27.05)   # bir önceki yılın Aralık ayına göre (TÜFE, Yİ-ÜFE); bültenden
