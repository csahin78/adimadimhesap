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

## Arama motoru kayıtları

| Servis | Hesap | Doğrulama | Sitemap |
|---|---|---|---|
| Google Search Console | csahin78@gmail.com | DNS TXT (`google-site-verification=…`) | gönderildi (14.12.2026) |
| Bing Webmaster Tools | csahin78@gmail.com | DNS CNAME `cc87ebc66905cbe8bd6443844cc69786 → verify.bing.com` (+ `msvalidate.01` meta etiketi tüm sayfalarda) | gönderildi (14.12.2026) |

Not: Bing'in meta etiketi doğrulaması Cloudflare Bot Fight Mode yüzünden başarısız oldu ("Body tag not found"); CNAME yöntemi çalıştı. DNS kaydını ve meta etiketini silmeyin.

## Yılbaşı gündem sayfaları (`yilbasi.py`)

`/2027-asgari-ucret/`, `/ocak-2027-memur-zammi/`, `/ocak-2027-emekli-zammi/`, `/2027-kidem-tazminati-tavani/` (+ kira Ocak 2027 sayfası `sayfalar.py`'de). Açıklama günü güncellenecek sabitler:

| Tarih | Sabit | Nerede |
|---|---|---|
| Asgari ücret açıklanınca (Aralık sonu) | `ASG_2027`; sayfa metnini "açıklandı" diline çevir, senaryo tablosunu gerçek rakamla değiştir | yilbasi.py |
| 4 Ocak 2027 (Aralık TÜFE) | `ARALIK`, `TUFE` listesine Aralık; `KIDEM_TAVAN` genelge çıkınca | yilbasi.py, ocak-2027-zam.html, sayfalar.py KIRA |
| Her ay TÜİK bülteni (sıradaki 4 Ocak 2027) | `VERI`'ye yeni satır, `YILBASI`, `SON_BULTEN`, `SIRADAKI` | tefe_tufe.py (+ sayfalar.py `KIRA`, kira-artis-hesaplama.html `ORANLAR`) |
| En düşük emekli aylığı değişirse | `EN_DUSUK_EMEKLI` | yilbasi.py, ocak-2027-zam.html |

## Borçlanma aracı (`borclanma_arac.py` → `borclanma-hesaplama.html`)

`/askerlik-dogum-borclanmasi-hesaplama/`. Tutarlar `donem.py`'deki asgari ücretten gelir; oranlar 5510 m.41 (doğum %32, diğerleri %45). Asgari ücret veya oran değişince `python3 borclanma_arac.py` çalıştırıp yayınlayın (html elle düzenlenmez).

## MTV aracı (`mtv_arac.py` → `mtv-hesaplama.html`)

`/mtv-hesaplama/`. 2026 tarifesi 58 Seri No'lu tebliğden; 2027 = 2026 × (1 + `ORAN_2027`). 2027 tebliği/kararı çıkınca `ORAN_2027`'yi düzeltip `KESIN_2027`'ye kaynağı yazın ("tahmini" ibareleri kendiliğinden kalkar), testlerdeki `Mtv.ORAN`'ı ve basın rakamlarını güncelleyin, `python3 mtv_arac.py` çalıştırıp yayınlayın (html elle düzenlenmez). Değer dilimi aracın ilk tescil yılındaki sınırlara göre belirlenir (`ESIK`).

## Rehber yazıları (`rehber.py`)

`/rehber/` + 6 yazı (maaş, kıdem, emeklilik, kredi, kira, işsizlik). Oranlar yazıların içinde sabit metin olarak geçer; yıllık parametre güncellemesinde (asgari ücret, vergi dilimleri, kıdem tavanı, işsizlik tavanı) `rehber.py` de taranmalı.

## Kredi ve mevduat otomatik sayfaları (`kredi_mevduat.py`)

`/kredi-hesaplama/{tutar}-tl-{ihtiyac|konut|tasit}-kredisi-taksiti/` (20 sayfa) ve `/mevduat-faizi-hesaplama/{tutar}-tl-mevduat-faizi-ne-kadar/` (8 sayfa). Faiz sütunları sabit senaryolardır (`KREDI`, `MEV_FAIZ`); piyasa oranları belirgin değişirse aralıkları kaydırın. Stopaj oranları değişirse `stopaj()`.

Analitik: Cloudflare Web Analytics (otomatik enjeksiyon, 14.12.2026) · IndexNow: Cloudflare Crawler Hints açık.

## Arayüz katmanı (Aralık 2026)
- `arayuz.py`: ortak CSS, mobil "Araçlar" menüsü, ana sayfa (arama kutusu, hazır soru çipleri, öne çıkan 3 araç, gruplu kartlar), güven rozeti (`GUNCEL` tarihi oran güncellenince değiştirilmeli), BreadcrumbList JSON-LD, sayfaya özel paylaşım görselleri (`site/og/*.png`, cairocffi ile her derlemede üretilir).
- `arayuz.js`: araç sayfalarına eklenir; mobilde yapışık sonuç çubuğu, sonuç bağlam satırı, sonuç değişince vurgu, 2–4 kısa seçenekli açılır listeleri düğmeye çevirme.
- Ana sayfa çipleri ve öne çıkan araç örnek satırları `build.py` içinde (`CIPLER`, `ORNEK`); oranlar değişince bunlar da güncellenmeli.

## Asgari ücret açıklandığı gün (yılbaşı geçişi)
1. `donem.py`: `ASG_2027_BRUT = 41287.50` gibi brüt tutarı ve `ASG_2027_TARIH = "24 Aralık 2026"` yaz.
2. `yilbasi.py`: `DURUM_TARIH`, gerekirse `arayuz.py`: `GUNCEL`.
3. `./yayinla.sh "2027 asgari ücret açıklandı"` → derler, `kontrol.py` ile bağlantı/JS/tutar kontrolü yapar, gönderir.
4. Search Console'da /2027-asgari-ucret/, /ocak-2027-zam-hesaplama/, /maas-hesaplama/ için dizine ekleme iste.
- Vergi dilimleri Resmî Gazete'de çıkınca `VERGI_2027` ve `VERGI_2027_KAYNAK` doldurulur; maaş aracında 2027 seçeneği açılır (1 Ocak'tan sonra varsayılan 2027).
- İşsizlik ve emekli maaşı araçları 1 Ocak 2027'den itibaren tarayıcıda kendiliğinden 2027 tutarını kullanır.
- Net hesabında SGK (%14) ve işsizlik (%1) kesintileri ayrı ayrı kuruşa yuvarlanır (`donem.k`); 2026 için 28.075,50 TL'yi birebir verir.

## Birim testleri (testler/test_araclar.py)
- `python3 build.py && python3 -m unittest testler.test_araclar -v`. `yayinla.sh` her yayında çalıştırır; test kalırsa yayın durur.
- Beklenen değerler araç kodundan değil mevzuat formülünden (Decimal) veya yayımlanmış resmî rakamlardan gelir. Tarih 24.12.2026'ya sabittir; 2027 geçişi ayrı sınıflarda denenir.
- Oran değişince (TÜFE, kıdem tavanı, asgari ücret, vergi dilimi, stopaj) hem araçtaki parametre hem testteki beklenen değer güncellenir.
- Araçların asıl kaynağı kökteki `*.html` dosyalarıdır; `uc_arac.py` ilk üretim betiğidir, çalıştırılırsa sonraki düzeltmeleri siler.
- `testler/test_derin.py`: rastgele karşılaştırma, bozuk giriş, dolu gelen bağlantılar, hazır sayfaların tabloları, sayılara gelen ekler.
- Metinde sayıya ek gelecekse elle yazma: Python'da `ekler.sonek(sayi, "de")`, araç sayfalarında `sonek(sayi, 'de')`.
