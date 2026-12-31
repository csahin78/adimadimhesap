"""Araç sayfalarını site/ klasörüne temiz adreslerle kurar; ortak başlık, alt bilgi, meta etiketleri, sitemap, robots, 404 üretir."""
import re, shutil, pathlib, datetime

SITE = "https://adimadimhesap.com"
AD = "Adım Adım Hesap"
OUT = pathlib.Path("site")
TODAY = datetime.date.today().isoformat()

ARACLAR = [  # (kaynak, slug, menü adı, kısa açıklama, ikon)
 ("maas-net-brut.html", "maas-hesaplama", "Maaş Hesaplama", "Brütten nete, netten brüte; 12 aylık tablo ve işveren maliyeti.", "₺"),
 ("ocak-2027-zam.html", "ocak-2027-zam-hesaplama", "Ocak 2027 Zammı", "Emekli, memur, asgari ücretli ve özel sektör için yeni maaş.", "↗"),
 ("emeklilik-hesaplama.html", "ne-zaman-emekli-olurum", "Ne Zaman Emekli Olurum?", "Sigorta girişinize göre yaş, prim günü ve en erken emeklilik tarihi.", "⌛"),
 ("borclanma-hesaplama.html", "askerlik-dogum-borclanmasi-hesaplama", "Askerlik ve Doğum Borçlanması", "2026 ve 2027 tutarı, beklemenin maliyeti, giriş tarihine ve EYT'ye etkisi.", "🎖"),
 ("emekli-maasi-hesaplama.html", "emekli-maasi-hesaplama", "Emekli Maaşı Tahmini", "Prim günü ve kazanca göre üç dönemli karma hesapla tahmini aylık.", "💵"),
 ("kidem-ihbar-tazminati.html", "kidem-tazminati-hesaplama", "Kıdem ve İhbar Tazminatı", "Çalışma süresi, tavan ve kesintilerle net tazminat.", "📄"),
 ("kredi-hesaplama.html", "kredi-hesaplama", "Kredi Hesaplama", "KKDF ve BSMV dahil taksit; vade ve faiz karşılaştırması.", "🏦"),
 ("mevduat-faizi-hesaplama.html", "mevduat-faizi-hesaplama", "Mevduat Faizi", "Stopaj dahil net getiri, teklif karşılaştırma, vade yenileme.", "💰"),
 ("mtv-hesaplama.html", "mtv-hesaplama", "MTV (Araba Vergisi)", "Motor hacmi ve yaşa göre 2027 vergisi, taksitler ve verginin düşeceği yıl.", "🚗"),
 ("kira-artis-hesaplama.html", "kira-artis-hesaplama", "Kira Artışı", "Yenileme ayına göre yasal tavan; TÜFE, ÜFE veya kendi oranınızla yeni kira.", "🏠"),
 ("yillik-izin-hesaplama.html", "yillik-izin-hesaplama", "Yıllık İzin", "Kıdeme göre izin günü, biriken hak ve kullanılmayan izin ücreti.", "🏖"),
 ("fazla-mesai-hesaplama.html", "fazla-mesai-hesaplama", "Fazla Mesai", "Saatlik ücret, %50 ve %25 zamlı mesai, hafta tatili ve genel tatil ücreti.", "⏱"),
 ("issizlik-maasi-hesaplama.html", "issizlik-maasi-hesaplama", "İşsizlik Maaşı", "Son 4 ay ücretine göre aylık ödenek, süre ve toplam tutar.", "🧾"),
 ("enflasyon-hesaplama.html", "enflasyon-hesaplama", "Alım Gücü", "Geçmişteki para bugün kaç TL? Toplam enflasyon, yıllık ortalama ve grafik.", "📈"),
]

LOGO = '<svg viewBox="0 0 64 64" width="30" height="30" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#2f6fdd"/><path d="M15 44 L27 32 L35 39 L49 22" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M40 22 H49 V31" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

import arayuz
NAV_CSS = """
  .brand{white-space:nowrap}
  nav.menu{display:flex;gap:2px;flex-wrap:wrap;align-items:center;justify-content:flex-end}
  nav.menu a{color:var(--muted);text-decoration:none;font-size:.88rem;padding:6px 9px;border-radius:8px}
  nav.menu a:hover,nav.menu a.on{color:var(--accent);background:var(--accent-soft)}
  @media (max-width:760px){nav.menu{display:none}}
  footer{color:var(--muted);font-size:.85rem;padding:28px 20px;border-top:1px solid var(--line);margin-top:20px}
  footer .fwrap{max-width:1040px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:18px}
  footer h4{margin:0 0 8px;font-size:.85rem;color:var(--text)}
  footer a{color:var(--muted);text-decoration:none;display:block;padding:3px 0}
  footer a:hover{color:var(--accent)}
  footer .copy{max-width:1040px;margin:18px auto 0;font-size:.8rem}
""" + arayuz.CSS

def header(active):
    ana = ["maas-hesaplama", "ocak-2027-zam-hesaplama", "ne-zaman-emekli-olurum", "kidem-tazminati-hesaplama", "kredi-hesaplama", "kira-artis-hesaplama"]
    links = "".join(f'<a href="/{s}/"{" class=on" if s==active else ""}>{m}</a>' for _, s, m, _, _ in ARACLAR if s in ana)
    links += f'<a href="/rehber/"{" class=on" if active=="rehber" else ""}>Rehber</a><a href="/#araclar">Tüm araçlar ›</a>'
    return f'<header><div class="wrap"><a class="brand" href="/">{LOGO}{AD}</a><nav class="menu">{links}</nav>{arayuz.mobil_menu(ARACLAR, active)}</div></header>'

def footer():
    links = "".join(f'<a href="/{s}/">{m}</a>' for _, s, m, _, _ in ARACLAR)
    return f"""<footer><div class="fwrap">
  <div><h4>Araçlar</h4>{links}</div>
  <div><h4>Site</h4><a href="/">Ana sayfa</a><a href="/rehber/">Rehber</a><a href="/hakkinda/">Hakkında</a><a href="/gizlilik/">Gizlilik ve çerezler</a><a href="/iletisim/">İletişim</a></div>
  <div><h4>Uyarı</h4><p style="margin:0">Hesaplamalar bilgilendirme amaçlıdır; resmî kurumların ve bankanızın hesabı esastır. Oranlar yasal değişikliklerde güncellenir.</p></div>
</div><div class="copy">© {datetime.date.today().year} {AD} · adimadimhesap.com</div></footer>"""

def meta(slug, title, desc):
    url = f"{SITE}/{slug}/" if slug else SITE + "/"
    return f"""<link rel="canonical" href="{url}">
<meta name="msvalidate.01" content="17B1DA964818FA3CAF1C89E551C174F9">
<meta name="yandex-verification" content="5be7b939de2371df">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/logo-512.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="{AD}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{arayuz.og_kaydet(slug, title, desc)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{desc}">
{arayuz.breadcrumb(slug, title, {sl: m for _, sl, m, _, _ in ARACLAR})}"""

import sayfalar, yilbasi, rehber, kredi_mevduat, donem, tefe_tufe, mtv_arac
_A27 = donem.asg27()
from yilbasi import GUNDEM_HTML as GUNDEM
HAZIR = {
 "maas-hesaplama": """<section class="card"><h2>Hazır hesaplar</h2><p>Brütten nete: """ + " · ".join(f"<a href='/maas-hesaplama/{b}-tl-brut-maas-net-ne-kadar/'>{b:,} TL</a>".replace(",", ".") for b in [45000,50000,60000,75000,90000,100000,150000,200000]) + """ · <a href="/maas-hesaplama/brut-net-maas-tablosu/">tüm tablo</a></p></section>""",
 "kira-artis-hesaplama": """<section class="card"><h2>Aylara göre kira artış oranı</h2><p>""" + " · ".join(f"<a href='/kira-artis-hesaplama/{s}-kira-artis-orani/'>{a}</a>" for a, s in [("Ocak 2027","ocak-2027"),("Aralık 2026","aralik-2026"),("Kasım 2026","kasim-2026"),("Ekim 2026","ekim-2026"),("Eylül 2026","eylul-2026"),("Ağustos 2026","agustos-2026"),("Temmuz 2026","temmuz-2026")]) + """</p></section>""",
 "ocak-2027-zam-hesaplama": GUNDEM,
 "kidem-tazminati-hesaplama": GUNDEM + """<section class="card"><h2>Çalışma yılına göre</h2><p>""" + " · ".join(f"<a href='/kidem-tazminati-hesaplama/{n}-yil-calisan-ne-kadar-kidem-tazminati-alir/'>{n} yıl</a>" for n in [1,2,3,5,7,10,15,20,25,30]) + """</p></section>""",
 "ne-zaman-emekli-olurum": """<section class="card"><h2>Giriş yılına göre</h2><p>""" + " · ".join(f"<a href='/ne-zaman-emekli-olurum/{y}-girisli-ne-zaman-emekli-olur/'>{y} girişli</a>" for y in [1990,1995,1998,1999,2000,2003,2005,2008,2010,2015,2020]) + """ · <a href="/ne-zaman-emekli-olurum/giris-yilina-gore/">tüm yıllar</a></p></section>""",
}

HAZIR["kredi-hesaplama"] = """<section class="card"><h2>Hazır hesaplar</h2><p>İhtiyaç: """ + " · ".join(f"<a href='/kredi-hesaplama/{x}-tl-ihtiyac-kredisi-taksiti/'>{x:,} TL</a>".replace(",", ".") for x in [50000,100000,200000,300000,500000,1000000]) + """<br>Konut: """ + " · ".join(f"<a href='/kredi-hesaplama/{x}-tl-konut-kredisi-taksiti/'>{x:,} TL</a>".replace(",", ".") for x in [1000000,2000000,3000000,5000000]) + """<br>Taşıt: """ + " · ".join(f"<a href='/kredi-hesaplama/{x}-tl-tasit-kredisi-taksiti/'>{x:,} TL</a>".replace(",", ".") for x in [500000,1000000,1500000]) + """</p><p>Araç alacaksanız: <a href="/mtv-hesaplama/">yıllık araba vergisi (MTV) hesaplama</a></p></section>"""
HAZIR["mevduat-faizi-hesaplama"] = """<section class="card"><h2>Tutara göre</h2><p>""" + " · ".join(f"<a href='/mevduat-faizi-hesaplama/{x}-tl-mevduat-faizi-ne-kadar/'>{x:,} TL</a>".replace(",", ".") for x in [100000,250000,500000,1000000,2000000,5000000]) + """</p></section>"""
YAZI = {  # kısa ad: (slug, bağlantı metni)
 "maas": ("brutten-nete-maas-nasil-hesaplanir", "Brütten nete maaş nasıl hesaplanır?"),
 "kidem": ("kidem-tazminati-kimlere-verilir-nasil-hesaplanir", "Kıdem tazminatı kimlere verilir, nasıl hesaplanır?"),
 "emekli": ("ne-zaman-emekli-olurum-eyt-sartlari", "EYT, 1999–2008 ve 2008 sonrası emeklilik şartları"),
 "kredi": ("kredi-faizi-nasil-hesaplanir", "Kredi faizi nasıl hesaplanır?"),
 "kira": ("kira-artis-orani-nasil-belirlenir", "Kira artış oranı nasıl belirlenir?"),
 "issizlik": ("issizlik-maasi-sartlari-ne-kadar", "İşsizlik maaşı şartları, süresi ve tutarı"),
}
REHBER_MAP = {  # araç (ve altındaki otomatik sayfalar) → ilgili yazılar
 "maas-hesaplama": ["maas"], "ocak-2027-zam-hesaplama": ["maas"], "fazla-mesai-hesaplama": ["maas"],
 "kidem-tazminati-hesaplama": ["kidem", "issizlik"], "yillik-izin-hesaplama": ["kidem"], "issizlik-maasi-hesaplama": ["issizlik", "kidem"],
 "ne-zaman-emekli-olurum": ["emekli"], "askerlik-dogum-borclanmasi-hesaplama": ["emekli"], "emekli-maasi-hesaplama": ["emekli"], "kredi-hesaplama": ["kredi"],
 "kira-artis-hesaplama": ["kira"], "enflasyon-hesaplama": ["kira"],
}
def rehber_kutusu(arac):
    if arac not in REHBER_MAP: return ""
    return '<section class="card"><h2>Rehber</h2><p>' + "<br>".join(f'<a href="/rehber/{YAZI[y][0]}/">{YAZI[y][1]}</a>' for y in REHBER_MAP[arac]) + "</p></section>"
TEFE_KUTU = f'<section class="card"><h2>TEFE-TÜFE oranları</h2><p><a href="/{tefe_tufe.SLUG}/">{tefe_tufe.sonraki(tefe_tufe.VERI[-1][0])} TEFE-TÜFE oranları ve son 12 ayın tablosu</a></p></section>'
for k in ("kira-artis-hesaplama", "enflasyon-hesaplama"): HAZIR[k] = HAZIR.get(k, "") + TEFE_KUTU
for k in REHBER_MAP: HAZIR[k] = HAZIR.get(k, "") + rehber_kutusu(k)

def duyuru(slug):
    """Asgari ücret açıklanınca ilgili araçların başına kısa duyuru."""
    if not _A27 or slug not in ("maas-hesaplama", "ocak-2027-zam-hesaplama", "issizlik-maasi-hesaplama", "emekli-maasi-hesaplama"):
        return ""
    ek = ""
    if slug == "maas-hesaplama":
        ek = " 2027 vergi dilimleri de yayımlandı; yıl seçiminden 2026 ile 2027'yi karşılaştırabilirsiniz." if donem.VERGI_2027 else " 2027 vergi dilimleri Resmî Gazete'de yayımlanınca bu araç 2027'ye göre de hesaplayacak."
    elif slug in ("issizlik-maasi-hesaplama", "emekli-maasi-hesaplama"):
        ek = " Araç 1 Ocak 2027'den itibaren yeni tutarla hesaplar."
    return (f'<div class="rule" style="border-left:4px solid var(--accent);margin-top:10px"><strong>2027 asgari ücret açıklandı:</strong> '
            f'net {sayfalar.fmt(_A27["net"])} TL, brüt {sayfalar.fmt(_A27["brut"])} TL ({sayfalar.pct(_A27["zam"]*100)} artış).{ek} '
            f'<a href="/2027-asgari-ucret/">Ayrıntılar</a></div>')

def build_tool(src, slug):
    s = pathlib.Path(src).read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", s).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    s = s.replace(f"<title>{title}</title>", f"<title>{title} | {AD}</title>")
    s = re.sub(r'<link rel="icon"[^>]*>\n?', "", s)
    s = s.replace(f'<meta name="description" content="{desc}">', meta(slug, title, desc), 1)
    s = re.sub(r"<header>.*?</header>", header(slug), s, count=1, flags=re.S)
    s = re.sub(r"<footer>.*?</footer>", footer(), s, count=1, flags=re.S)
    s = re.sub(r'(<p class="sub">.*?</p>)', lambda m: m.group(1) + arayuz.guven(slug) + duyuru(slug), s, count=1, flags=re.S)
    s = s.replace("</head>", donem.js() + "\n</head>", 1)
    ek = HAZIR.get(slug)
    if ek: s = s.replace("</main>", ek + "\n</main>", 1)
    s = re.sub(r"\n  footer\{[^\n]*\}", "", s)  # eski footer stili
    s = s.replace("</style>", NAV_CSS + "</style>", 1)
    s = re.sub(r"Son güncelleme: \d\d\.\d\d\.\d{4}", "Son güncelleme: " + arayuz.GUNCEL_OZEL.get(slug, arayuz.GUNCEL), s)  # üstteki tarihle aynı
    s = s.replace("</body>", "<script>" + pathlib.Path("gorsel.js").read_text(encoding="utf-8") + "</script>\n<script>" + pathlib.Path("zincir.js").read_text(encoding="utf-8") + "</script>\n<script>" + pathlib.Path("arayuz.js").read_text(encoding="utf-8") + "</script>\n</body>", 1)
    d = OUT / slug; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(s, encoding="utf-8")
    return title, desc

def page(slug, title, desc, body, active=None):
    if active and slug.startswith(active + "/"): body += rehber_kutusu(active)   # otomatik sayfalardan rehber yazılarına bağlantı
    css = pathlib.Path("maas-net-brut.html").read_text(encoding="utf-8")
    css = re.search(r"<style>(.*?)</style>", css, re.S).group(1)
    css = re.sub(r"\n  footer\{[^\n]*\}", "", css)
    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}{'' if slug=='' else ' | ' + AD}</title>
{meta(slug, title, desc)}
<style>{css}{NAV_CSS}
{arayuz.SAYFA_CSS}
</style>
</head>
<body>
{header(active)}
<main class="wrap">
{body}
</main>
{footer()}
</body>
</html>"""
    d = OUT / slug if slug else OUT
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, encoding="utf-8")

# ---- kur ----
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
urls = [SITE + "/"]
for src, slug, *_ in ARACLAR:
    build_tool(src, slug); urls.append(f"{SITE}/{slug}/")

# yıl ve tutar bazlı otomatik sayfalar
urls += yilbasi.yilbasi_sayfalari(page, SITE)
urls += tefe_tufe.tefe_tufe_sayfasi(page, SITE)
urls += rehber.rehber_sayfalari(page, SITE)
urls += kredi_mevduat.kredi_sayfalari(page, SITE)
urls += kredi_mevduat.mevduat_sayfalari(page, SITE)
urls += sayfalar.maas_sayfalari(page, SITE)
urls += sayfalar.emeklilik_sayfalari(page, SITE)
urls += sayfalar.kira_sayfalari(page, SITE)
urls += sayfalar.kidem_sayfalari(page, SITE)

# ana sayfa (rehber listesi dolduktan sonra)
kartlar = "".join(f'<a class="arac" href="/{sl}/"><span class="ikon">{arayuz.ikon(sl)}</span><h3>{m}</h3><p>{d}</p><span class="git">Hesapla →</span></a>' for _, sl, m, d, _ in ARACLAR)
_e5 = yilbasi.bes_aylik(); _m5 = yilbasi.memur(_e5)[1]
ORNEK = {"maas-hesaplama": "50.000 TL brüt → 41.549,77 TL net (Ocak 2027)",
         "ne-zaman-emekli-olurum": "EYT'de yaş şartı yok; 1999–2008 girişte 58/60 yaş",
         "ocak-2027-zam-hesaplama": f"SSK-Bağ-Kur {sayfalar.pct(_e5*100)}, memur {sayfalar.pct(_m5*100)} (şimdilik)"}
CIPLER = [("50.000 TL brüt kaç net?", "/maas-hesaplama/50000-tl-brut-maas-net-ne-kadar/"),
          ("1999 girişli ne zaman emekli olur?", "/ne-zaman-emekli-olurum/1999-girisli-ne-zaman-emekli-olur/"),
          ("1.6 motor {} MTV ne kadar?".format(mtv_arac.YIL), "/mtv-hesaplama/?hacim=1"),
          ("Aralık kira artışı %31,13", "/kira-artis-hesaplama/aralik-2026-kira-artis-orani/"),
          ("Ocak 2027 emekli zammı", "/ocak-2027-emekli-zammi/"),
          ("18 ay askerlik borçlanması", "/askerlik-dogum-borclanmasi-hesaplama/?gun=540"),
          ("10 yıl çalışan kıdem tazminatı", "/kidem-tazminati-hesaplama/10-yil-calisan-ne-kadar-kidem-tazminati-alir/")]
if _A27:
    CIPLER = [(f"2027 asgari ücret: net {sayfalar.fmt(_A27['net'])} TL", "/2027-asgari-ucret/")] + CIPLER[:6]
ARA = [[m, f"/{sl}/", "Araç", d + " " + sl.replace("-", " ")] for _, sl, m, d, _ in ARACLAR]
ARA += [[t.split(":")[0].split("(")[0].strip(), f"/rehber/{sl}/", "Rehber", d] for sl, t, d, _ in rehber.REHBERLER]
ARA += [[f"2027 asgari ücret: net {sayfalar.fmt(_A27['net'])} TL" if _A27 else "2027 asgari ücret ne kadar olacak?", "/2027-asgari-ucret/", "Gündem", "asgari ucret 2027 net brut zam isveren maliyeti aciklandi"],
        [f"{tefe_tufe.sonraki(tefe_tufe.VERI[-1][0])} TEFE-TÜFE oranları", f"/{tefe_tufe.SLUG}/", "Gündem", "tefe tufe ufe enflasyon oranlari kira aralik kasim ocak"],
        ["Ocak 2027 memur zammı", "/ocak-2027-memur-zammi/", "Gündem", "memur maas zam enflasyon farki toplu sozlesme"],
        ["Ocak 2027 emekli zammı", "/ocak-2027-emekli-zammi/", "Gündem", "emekli maas zam ssk bagkur"],
        ["2027 kıdem tazminatı tavanı", "/2027-kidem-tazminati-tavani/", "Gündem", "kidem tavan tazminat 2027"]]
ARA += [[f"{a} kira artış oranı", f"/kira-artis-hesaplama/{sl}-kira-artis-orani/", "Kira", "kira artis orani tufe"] for a, sl, *_ in sayfalar.KIRA]
page("", f"{AD} – Maaş, Emeklilik, Tazminat, Kredi ve Faiz Hesaplama",
     "Maaş net-brüt, emeklilik tarihi, kıdem tazminatı, kredi taksiti, mevduat getirisi ve Ocak 2027 zammı: güncel oranlarla, adım adım açıklamalı hesaplama araçları.",
     arayuz.ana_sayfa(ARACLAR, yilbasi.GUNDEM_HTML, ORNEK, ARA, CIPLER) + """
""" + '<section class="card" style="margin-top:24px"><h2>Rehber yazıları</h2><p>' + "<br>".join(f'<a href="/rehber/{y}/">{a}</a>' for y, a in YAZI.values()) + "</p></section>" + """
<section class="card" style="margin-top:24px"><h2>Neden adım adım?</h2>
<div class="prose"><p>Çoğu hesaplama sitesi size tek bir rakam verir. Bordronuzla tutmayınca neden tutmadığını anlayamazsınız. Buradaki her araç, sonucun altında hesabı satır satır açar: hangi oran uygulandı, hangi istisna düşüldü, hangi tavan devreye girdi.</p>
<p>Araçlar yalnızca yasal parametreleri (vergi dilimleri, SGK tavanı, kıdem tavanı, stopaj, KKDF/BSMV) kullanır; banka veya kurum reklamı içermez. Her sayfanın altında parametrenin kaynağı ve son güncelleme tarihi yer alır.</p></div></section>""")


# hakkında
page("hakkinda", "Hakkında", f"{AD} nedir, kim yapıyor, veriler nereden geliyor.",
     f"""<h1>Hakkında</h1><section class="card prose">
<p>{AD}, Türkiye'de çalışan ve emeklilerin en sık ihtiyaç duyduğu hesaplamaları güncel yasal oranlarla ve adım adım açıklamayla sunan bağımsız bir sitedir. Adım Adım Geometri'yi yapan ekibin ikinci projesidir.</p>
<p>Parametreler Resmî Gazete, Gelir İdaresi Başkanlığı, SGK, TÜİK ve Hazine ve Maliye Bakanlığı duyurularından alınır; her sayfada kaynak ve son güncelleme tarihi belirtilir. Hata bildirmek veya yeni araç önermek için <a href="/iletisim/">iletişim</a> sayfasını kullanabilirsiniz.</p>
<p>Site reklam geliriyle ayakta durur; hiçbir banka veya finans kuruluşuyla iş ortaklığı yoktur, araçlarda ürün yönlendirmesi yapılmaz.</p></section>""", "hakkinda")

# gizlilik
page("gizlilik", "Gizlilik ve Çerez Politikası", f"{AD} gizlilik ve çerez politikası: hangi veriler işlenir, çerezler ne için kullanılır.",
     f"""<h1>Gizlilik ve Çerez Politikası</h1><section class="card prose">
<h3>Girdiğiniz veriler</h3><p>Araçlara yazdığınız maaş, tarih, prim günü gibi bilgiler yalnızca tarayıcınızda işlenir; sunucuya gönderilmez, kaydedilmez. Sayfayı kapattığınızda silinir.</p>
<h3>Çerezler ve reklamlar</h3><p>Sitede Google AdSense reklamları gösterilebilir. Google ve reklam ortakları, ilgi alanına dayalı reklam sunmak için çerez kullanabilir; bu çerezler sizi bu ve diğer sitelerdeki ziyaretlerinize göre tanımlar. Kişiselleştirilmiş reklamları <a href="https://www.google.com/settings/ads" rel="noopener">Google Reklam Ayarları</a> üzerinden kapatabilirsiniz.</p>
<h3>İstatistikler</h3><p>Ziyaret sayıları ve en çok kullanılan araçlar gibi toplu istatistikler, çerez kullanmayan ve kişisel veri toplamayan Cloudflare Web Analytics ile ölçülür.</p>
<h3>Haklarınız</h3><p>6698 sayılı KVKK kapsamında verilerinize ilişkin taleplerinizi <a href="/iletisim/">iletişim</a> sayfasındaki adrese iletebilirsiniz. Site kişisel veri saklamadığı için çoğu talep çerezleri tarayıcınızdan temizlemekle karşılanır.</p>
<p class="small">Son güncelleme: {TODAY}</p></section>""", "gizlilik")

# iletişim
page("iletisim", "İletişim", f"{AD} ile iletişim: hata bildirimi, araç önerisi, iş birliği.",
     f"""<h1>İletişim</h1><section class="card prose">
<p>Hesaplamada bir hata gördüyseniz, bir oran güncel değilse veya yeni bir araç öneriniz varsa yazın: <strong>iletisim@adimadimhesap.com</strong></p>
<p>Hata bildirirken hangi aracı kullandığınızı, girdiğiniz değerleri ve beklediğiniz sonucu yazarsanız en kısa sürede düzeltiriz.</p>
</section>""", "iletisim")

# 404
page("404", "Sayfa bulunamadı", "Aradığınız sayfa yok.", f"""<h1>Sayfa bulunamadı</h1><p class="sub">Aradığınız adres taşınmış veya hiç olmamış olabilir.</p><div class="araclar">{kartlar}</div>""")
shutil.move(OUT / "404" / "index.html", OUT / "404.html"); (OUT / "404").rmdir()

# statik dosyalar
for f in ["favicon.svg", "logo.svg"]: shutil.copy(f, OUT / f)
print("OG görseli:", arayuz.og_uret(OUT / "og"))
for f in ["og.png", "logo-512.png"]:
    if pathlib.Path(f).exists(): shutil.copy(f, OUT / f)
urls += [f"{SITE}/hakkinda/", f"{SITE}/gizlilik/", f"{SITE}/iletisim/"]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(f"""User-agent: *
Allow: /
# Cloudflare e-posta gizleme bağlantıları (dizine eklenmesin)
Disallow: /cdn-cgi/

# Yapay zekâ eğitiminde kullanılmasın (arama sonuçlarını etkilemez)
User-agent: Google-Extended
Disallow: /

User-agent: Applebot-Extended
Disallow: /

User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: CCBot
Disallow: /

Sitemap: {SITE}/sitemap.xml
""", encoding="utf-8")
(OUT / "_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n", encoding="utf-8")
print("kuruldu:", *sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()), sep="\n  ")
