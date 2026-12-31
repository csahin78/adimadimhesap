"""Yılbaşı geçiş parametreleri.

Asgari ücret açıklanınca yalnızca ASG_2027_BRUT ve ASG_2027_TARIH'i doldurup
`./yayinla.sh "2027 asgari ücret açıklandı"` çalıştır. 2027 vergi dilimleri
Resmî Gazete'de yayımlanınca VERGI_2027'yi doldur; maaş aracında 2027 seçeneği açılır.

Bağlı yerler:
  - /2027-asgari-ucret/ sayfası "açıklandı" düzenine geçer (başlık, tablo, SSS)
  - gündem kutusu, ana sayfa çipi ve arama önerisi
  - Ocak 2027 zam aracı (asgari ücretli sekmesi gerçek rakamı gösterir)
  - maaş aracında duyuru satırı; VERGI_2027 de varsa yıl seçiminde 2027
  - işsizlik maaşı ve emekli maaşı araçları 1 Ocak 2027'den itibaren 2027 asgari ücretini kullanır
"""
import json
import ekler

ASG_2026_BRUT = 33030.00
ASG_2027_BRUT = 42966.00      # örn. 41287.50  (aylık brüt, TL)
ASG_2027_TARIH = "22 Aralık 2026"     # örn. "24 Aralık 2026"  (açıklandığı gün)
ASG_2027_RG = "25 Aralık 2026 tarihli ve 33471 sayılı"   # kararın yayımlandığı Resmî Gazete
DESTEK_2026, DESTEK_2027 = 1270, 2270   # işverene aylık asgari ücret desteği (TL)
VERGI_2027 = [(240000, .15), (500000, .20), (1900000, .27), (6700000, .35), (None, .40)]   # ücret gelirleri
VERGI_2027_KAYNAK = "337 Seri No.lu Gelir Vergisi Genel Tebliği (31.12.2026 tarihli ve 33477 sayılı Resmî Gazete, 5. mükerrer)"
GECIS = "2027-01-01T00:00:00+03:00"

# 2026 teşvik oranlarıyla işveren maliyeti katsayıları (yilbasi senaryo tablosuyla aynı)
IMALAT, DIGER, INDIRIMSIZ = 1.1875, 1.2175, 1.2375


def k(x):
    """Kuruşa yarım yukarı yuvarlama (JS Math.round ile aynı sonuç)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(repr(round(x, 6))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def asg27():
    """Açıklanmışsa 2027 asgari ücretten türeyen değerler, açıklanmamışsa None."""
    b = ASG_2027_BRUT
    if not b:
        return None
    sgk, iss = k(b * 0.14), k(b * 0.01)   # kesintiler ayrı ayrı kuruşa yuvarlanır (bordro uygulaması)
    m = round(b - sgk - iss, 2)
    return {
        "brut": b, "net": m, "gunluk": round(b / 30, 2), "saatlik": round(b / 225, 2),
        "sgk": sgk, "iss": iss,
        "imalat": k(b * IMALAT), "diger": k(b * DIGER), "indirimsiz": k(b * INDIRIMSIZ),
        "tavan": round(b * 9, 2), "iss_taban": round(b * 0.40, 2), "iss_tavan": round(b * 0.80, 2),
        "gss": round(b * 0.03, 2), "damga_ist": k(b * 0.00759), "gv_ocak_ist": k(m * 0.15),
        "zam": b / ASG_2026_BRUT - 1, "net_fark": round(m - ASG_2026_BRUT * 0.85, 2),
        "tarih": ASG_2027_TARIH or "",
    }


def js():
    """Araç sayfalarının <head> kısmına eklenen tanım."""
    d = {"asg27": ASG_2027_BRUT, "tarih": ASG_2027_TARIH,
         "vergi27": [[u, o] for u, o in VERGI_2027] if VERGI_2027 else None,
         "gecis": GECIS}
    return f"<script>var DONEM = {json.dumps(d, ensure_ascii=False)}; DONEM.gecis = Date.parse(DONEM.gecis); {ekler.JS}</script>"
