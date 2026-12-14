# Adım Adım Hesap — adimadimhesap.com

Adım adım açıklamalı kişisel finans hesaplama araçları (maaş, emeklilik, kıdem-ihbar, kredi, mevduat, zam).

## Yapı
- Kök dizindeki `*.html` dosyaları araçların kaynak sürümleridir (tek dosya, bağımlılık yok).
- `build.py` bunları `site/` altına temiz adreslerle (`/maas-hesaplama/` gibi) kurar; ortak başlık, alt bilgi, meta etiketleri, sitemap, robots ve 404'ü üretir.
- `faq_ld.py` her sayfadaki SSS'den FAQPage JSON-LD üretir (SSS değişince çalıştırın).
- Cloudflare Pages yayın dizini: `site`.

## Güncelleme takvimi
| Ne | Ne zaman | Nerede |
|---|---|---|
| Gelir vergisi dilimleri, asgari ücret, SGK tavanı | Her Ocak | `maas-net-brut.html` → `PARAMS` |
| Kıdem tavanı | Ocak ve Temmuz | `kidem-ihbar-tazminati.html` → `TAVAN` |
| Aylık TÜFE | Her ayın 3'ü | `ocak-2027-zam.html` → `TUFE` |
| Mevduat stopajı | Karar değişince | `mevduat-faizi-hesaplama.html` → `STOPAJ` |
| KKDF/BSMV | Karar değişince | `kredi-hesaplama.html` → `TUR` |
| Emeklilik tabloları | Yasa değişince | `emeklilik-hesaplama.html` → `EYT`, `Y2008` |

Her değişiklikten sonra: `python3 faq_ld.py && python3 build.py`
