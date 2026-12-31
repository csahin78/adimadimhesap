"""14 hesaplama aracının birim testleri.

Beklenen değerler araçların kodundan DEĞİL, mevzuattaki formülden (Decimal ile, burada ayrıca yazılmış)
veya resmî/bağımsız yayımlanmış rakamlardan gelir. Araçlar gerçek tarayıcıda, sabit tarihle çalıştırılır.

Kullanım:  python3 build.py && python3 -m unittest testler.test_araclar -v
"""
import functools, http.server, pathlib, re, threading, unittest
from decimal import Decimal as D, ROUND_HALF_UP
from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent.parent
BUGUN = "2026-12-24T09:00:00+03:00"
K = lambda x: D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP)          # kuruşa yuvarla
tr = lambda x: f"{K(x):,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")   # 1234.5 → 1.234,50
sayi = lambda s: D(re.search(r"-?[\d.]+(?:,\d+)?", s).group().replace(".", "").replace(",", "."))


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def setUpModule():
    global SRV, PW, TARAYICI, ADRES
    SRV = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Sessiz, directory=str(KOK / "site")))
    threading.Thread(target=SRV.serve_forever, daemon=True).start()
    ADRES = f"http://127.0.0.1:{SRV.server_port}/"
    PW = sync_playwright().start(); TARAYICI = PW.chromium.launch()


def tearDownModule():
    TARAYICI.close(); PW.stop(); SRV.shutdown()


class Arac(unittest.TestCase):
    slug = ""; bugun = BUGUN

    def setUp(self):
        self.ctx = TARAYICI.new_context(timezone_id="Europe/Istanbul", locale="tr-TR"); self.p = self.ctx.new_page()
        self.hatalar = []; self.p.on("pageerror", lambda e: self.hatalar.append(str(e)))
        self.p.clock.set_fixed_time(self.bugun); self.ac()

    def tearDown(self):
        self.ctx.close(); self.assertEqual(self.hatalar, [], "sayfada JavaScript hatası")

    def ac(self, q=""): self.p.goto(ADRES + self.slug + "/" + q)
    def js(self, kod, arg=None): return self.p.evaluate(kod, arg)

    def gir(self, **alan):
        """Alanları doldurur ve aracın kendi olaylarını tetikler."""
        for i, v in alan.items():
            self.js("""([i, v]) => { const e = document.getElementById(i);
                if (e.type === 'checkbox') e.checked = v; else e.value = v;
                e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); }""", [i, v])

    def hero(self): return self.js("() => document.querySelector('#result .hero .v, #sonuc .hero .v, #tiles .tile.main .v').textContent.trim()")
    def kutular(self): return dict(self.js("() => [...document.querySelectorAll('.tile')].map(t => [t.querySelector('.k').textContent.trim(), t.querySelector('.v').textContent.trim()])"))
    def tl(self, metin, beklenen): self.assertEqual(sayi(metin), K(beklenen))


# ------------------------------------------------------------------ 1) Maaş
DILIM26 = [(D(190000), D(".15")), (D(400000), D(".20")), (D(1500000), D(".27")), (D(5300000), D(".35")), (None, D(".40"))]

def gv(matrah, dilimler=DILIM26):
    t = alt = D(0)
    for ust, oran in dilimler:
        if matrah <= alt: break
        t += ((matrah if ust is None else min(matrah, ust)) - alt) * oran; alt = ust or alt
    return t

def bordro(brut, asg=D(33030), dilimler=DILIM26):
    """12 ayın neti: GVK 103 tarifesi, GVK 23/18 asgari ücret istisnası, damga ‰7,59, SGK tavanı 9 kat."""
    brut = D(brut); netler = []; kum = kasg = D(0)
    pek = min(brut, asg * 9); sgk, iss = K(pek * D(".14")), K(pek * D(".01"))
    m, masg = brut - sgk - iss, K(asg * D(".85"))
    for _ in range(12):
        vergi = max(D(0), (gv(kum + m, dilimler) - gv(kum, dilimler)) - (gv(kasg + masg, dilimler) - gv(kasg, dilimler)))
        damga = max(D(0), (brut - asg) * D(".00759"))
        netler.append(K(brut - sgk - iss - K(vergi) - K(damga))); kum += m; kasg += masg
    return netler

class Maas(Arac):
    slug = "maas-hesaplama"
    def aylar(self): return [sayi(x) for x in self.js("() => [...document.querySelectorAll('#tbl tbody tr')].map(r => r.children[8].textContent)")]

    def test_asgari_ucret_resmi_net(self):
        self.gir(amount="33.030"); self.tl(self.hero(), "28075.50")
        self.assertEqual(set(self.aylar()), {D("28075.50")}, "asgari ücretlinin neti yıl boyunca sabit olmalı")

    def test_12_ay_bordro(self):
        for b in ["33030", "40000", "50000", "75000", "100000", "150000", "297270", "350000", "1000000"]:
            with self.subTest(brut=b):
                self.gir(amount=tr(b)); self.assertEqual(self.aylar(), bordro(b))

    def test_yayimlanmis_bagimsiz_tablo(self):   # referandom.com 2026 tablosu: Ocak ve Aralık neti (tam TL)
        for b, ocak, aralik in [(40000, 33058, 32202), (50000, 40208, 36511), (75000, 58080, 51834), (100000, 75953, 67157)]:
            with self.subTest(brut=b):
                self.gir(amount=tr(b)); a = self.aylar()
                self.assertEqual((round(a[0]), round(a[11])), (ocak, aralik))

    def test_netten_brute_tutarli(self):
        for net in ["28075.50", "40000", "60000", "120000", "300000"]:
            with self.subTest(net=net):
                self.ac(f"?net={net}"); brut = sayi(self.kutular()["Brüt maaş"]); ocak = bordro(brut)[0]
                self.assertTrue(D(0) <= ocak - D(net) <= D("0.02"), f"{net} → {brut} → {ocak}")

    def test_isveren_maliyeti(self):
        for t, oran in [("5", ".1675"), ("2", ".1975"), ("0", ".2175")]:
            with self.subTest(tesvik=t):
                self.gir(tesvik=t, amount="50.000"); self.tl(self.kutular()["İşverene maliyet"], 50000 * (1 + D(oran) + D(".02")))


DILIM27 = [(D(240000), D(".15")), (D(500000), D(".20")), (D(1900000), D(".27")), (D(6700000), D(".35")), (None, D(".40"))]

class Maas2027(Arac):
    """337 Seri No.lu Gelir Vergisi Genel Tebliği (31.12.2026 RG 33477, 5. mükerrer), ücret gelirleri."""
    slug = "maas-hesaplama"; bugun = "2027-01-05T09:00:00+03:00"
    netler = Maas.aylar
    def test_2027_varsayilan_ve_dogru(self):
        self.assertEqual(self.js("() => document.getElementById('year').value"), "2027")
        for b in ["42966", "50000", "60000", "100000", "150000", "386694", "400000", "1000000"]:
            with self.subTest(brut=b): self.gir(amount=tr(b)); self.assertEqual(self.netler(), bordro(b, D(42966), DILIM27))
    def test_tebligdeki_sabit_vergiler(self):    # "500.000 TL'nin 240.000 TL'si için 36.000 TL" …
        for m, v in ((240000, 36000), (500000, 88000), (1900000, 466000), (6700000, 2146000)):
            with self.subTest(matrah=m): self.assertAlmostEqual(self.js(f"() => vergi({m}, PARAMS[2027].dilimler)"), v, 4)
    def test_yil_secimi(self):
        self.gir(amount="50.000"); self.assertEqual(self.hero(), "41.549,77 TL"); self.gir(year="2026"); self.assertEqual(self.hero(), "40.207,52 TL")
        self.ac("?brut=50000&yil=2026"); self.assertEqual(self.hero(), "40.207,52 TL")
    def test_asgari_ucret_kati(self):            # 41.549,77 ÷ 36.521,10 = 1,1; 2026: 40.207,52 ÷ 28.075,50 = 1,4
        m = lambda: self.js("() => document.querySelector('main').innerText"); self.gir(amount="50.000"); self.p.wait_for_timeout(300); self.assertIn("2027 net asgari ücretin 1,1 katı", m())
        self.gir(year="2026"); self.p.wait_for_timeout(300); self.assertIn("2026 net asgari ücretin 1,4 katı", m())
    def test_netten_brute(self):
        for net in ["36521.10", "45000", "100000"]:
            with self.subTest(net=net): self.ac(f"?net={net}&yil=2027"); b = sayi(self.kutular()["Brüt maaş"]); self.assertTrue(D(0) <= bordro(b, D(42966), DILIM27)[0] - D(net) <= D("0.02"))

class MaasYilsonu(Arac):                         # 31 Aralık'ta varsayılan 2026, seçenek 2027
    slug = "maas-hesaplama"
    def test_secenekler(self): self.assertEqual(self.js("() => [...document.getElementById('year').options].map(o => o.value).concat(document.getElementById('year').value)"), ["2026", "2027", "2026"])


# ------------------------------------------------------------------ 2) Ocak 2027 zammı
TUFE = [D(x) for x in ("1.78", "1.84", "1.84", "2.58", "1.11")]          # TÜİK Temmuz–Kasım 2026

def bilesik(*o):
    k = D(1)
    for x in o: k *= 1 + D(x) / 100
    return k

class Zam(Arac):
    slug = "ocak-2027-zam-hesaplama"
    def test_ssk_bagkur(self):
        for a in ["0,79", "1", "2,5"]:
            with self.subTest(aralik=a):
                z = bilesik(*TUFE, a.replace(",", ".")); self.gir(maas="30.000", aralik=a)
                self.tl(self.hero(), (z - 1) * 100); self.tl(self.kutular()["Yeni aylık"], 30000 * z)
    def test_memur(self):
        for a in ["0,79", "2"]:
            with self.subTest(aralik=a):
                self.ac("?grup=memur"); self.gir(maas="60.000", aralik=a)
                z = max(D(1), bilesik(*TUFE, a.replace(",", ".")) / D("1.07")) * D("1.05")
                self.tl(self.hero(), (z - 1) * 100); self.tl(self.kutular()["Yeni maaş"], 60000 * z)
    def test_eksi_aylik_enflasyon(self):
        self.gir(maas="30.000", aralik="-0,5"); self.tl(self.hero(), (bilesik(*TUFE, "-0.5") - 1) * 100)
    def test_asgari_ucret_2027_resmi(self):
        self.ac("?grup=asgari"); self.tl(self.hero(), "36521.10")
        metin = self.js("() => document.getElementById('senaryo').innerText")
        for t in ["42.966,00", "36.521,10", "51.022,13", "52.311,11", "386.694,00"]: self.assertIn(t, metin)
    def test_ozel_sektor(self):
        self.ac("?grup=ozel"); self.gir(ozelTur="ozel", ozelOran="35", maas="50.000"); self.tl(self.kutular()["Yeni maaş"], 67500)
        self.gir(ozelTur="yillik", aralik="1"); self.tl(self.hero(), (bilesik("28.94", 1) - 1) * 100)


# ------------------------------------------------------------------ 3) Ne zaman emekli olurum
class Emeklilik(Arac):
    slug = "ne-zaman-emekli-olurum"
    def hesap(self, cins, dogum, giris, prim, calisiyor="1"):
        self.js("c => setSex(c)", cins); self.gir(prim=str(prim), calisma=calisiyor, dogum=dogum, giris=giris); return self.hero()
    def gerekli_prim(self): return self.js("() => document.getElementById('result').innerText.match(/Prim günü: ([\\d.]+)/)[1]")

    def test_eyt_prim_tablosu(self):             # 506 geçici 81: giriş tarihi sınırlarının iki yanı
        E = [("23.11.1980", 5000), ("24.11.1980", 5075), ("23.05.1982", 5075), ("24.05.1982", 5150), ("23.11.1983", 5150), ("24.11.1983", 5225),
             ("24.05.1985", 5300), ("24.11.1986", 5375), ("24.05.1988", 5450), ("24.11.1989", 5525), ("24.05.1991", 5600), ("24.11.1992", 5675),
             ("24.05.1994", 5750), ("24.11.1995", 5825), ("24.05.1997", 5900), ("23.11.1998", 5900), ("24.11.1998", 5975), ("08.09.1999", 5975)]
        Kd = [("23.05.1985", 5000), ("24.05.1985", 5075), ("24.05.1986", 5150), ("24.05.1987", 5225), ("24.05.1988", 5300), ("24.05.1989", 5375),
              ("24.05.1990", 5450), ("24.05.1991", 5525), ("24.05.1992", 5600), ("24.05.1993", 5675), ("24.05.1994", 5750), ("24.05.1995", 5825),
              ("24.05.1996", 5900), ("23.05.1997", 5900), ("24.05.1997", 5975), ("08.09.1999", 5975)]
        for c, liste in (("E", E), ("K", Kd)):
            for t, gun in liste:
                with self.subTest(cins=c, giris=t):
                    self.hesap(c, "01.01.1960", t, 9000); self.assertEqual(self.gerekli_prim(), f"{gun:,}".replace(",", "."))

    def test_eyt_sartlari_dolmus(self): self.assertIn("Şartlarınız dolmuş", self.hesap("E", "01.01.1975", "01.06.1995", 6000))
    def test_eyt_18_yas_kurali(self):            # 16 yaşında giriş: 25 yıl 18 yaştan sayılır → 01.03.2028
        self.assertIn("01 Mart 2028", self.hesap("E", "01.03.1985", "01.06.1999", 7000).replace("1 Mart", "01 Mart").replace("001", "01"))
    def test_3600_gun_genelge_ornekleri(self):   # 2002 SGK genelgesi örnekleri (burhaneray.com): kademe SON dolan şarta göre
        for c, son, yas in [("K", "2005-06-15", 54), ("E", "2006-04-01", 57), ("E", "2002-11-23", 56)]:
            with self.subTest(son_sart=son): self.assertEqual(self.js("([c, t]) => kismiYas(c, d(t))", [c, son]), yas)
    def test_3600_gun_yas_tablosu(self):         # 506 geçici 81/C, sgk.gov.tr 4/a sayfası: kademe sınırlarının iki yanı
        for t, k, e in [("2002-05-23", 50, 55), ("2002-05-24", 52, 56), ("2005-05-23", 52, 56), ("2005-05-24", 54, 57), ("2008-05-23", 54, 57),
                        ("2008-05-24", 56, 58), ("2011-05-23", 56, 58), ("2011-05-24", 58, 59), ("2014-05-23", 58, 59), ("2014-05-24", 58, 60)]:
            with self.subTest(tarih=t): self.assertEqual(self.js("t => [kismiYas('K', d(t)), kismiYas('E', d(t))]", t), [k, e])
    def secenek(self): return self.js("() => document.querySelector('#result .hero .age').textContent")
    def test_3600_gun_secenegi(self):
        m = lambda: self.js("() => document.getElementById('result').innerText")
        self.assertIn("2030", self.hesap("E", "01.03.1970", "01.06.1995", 3800, "0")); self.assertIn("60 yaşında", self.secenek())   # çalışmıyor: EYT günü dolmaz
        self.assertIn("2028", self.hesap("K", "01.03.1970", "01.06.1995", 3800, "0")); self.assertIn("58 yaşında", self.secenek()); self.assertIn("3.600 gün", self.secenek())
        self.assertIn("Şartlarınız dolmuş", self.hesap("E", "01.03.1966", "01.06.1995", 3700)); self.assertIn("Yaştan emeklilik", self.secenek())
        self.assertIn("Şartlarınız dolmuş", self.hesap("K", "01.03.1955", "01.06.1985", 3700)); self.assertIn("52–58", m())      # 50 yaş 01.03.2005'te doldu
        self.assertIn("Prim günü eksik", self.hesap("E", "01.03.1970", "01.06.1995", 3599, "0"))
        self.hesap("E", "01.03.1960", "01.06.1995", 6000); self.assertIn("EYT emekliliği", self.secenek())                       # ikisi de dolmuşsa EYT
        self.hesap("E", "01.03.1970", "08.09.1999", 3800); self.assertIn("Yaştan emeklilik (3.600", m())
        self.hesap("E", "01.03.1970", "09.09.1999", 3800); self.assertNotIn("3.600", m())                                        # sonraki dönemde bu seçenek yok
    def test_1999_2008_yas(self):
        self.assertIn("2038", self.hesap("E", "15.06.1978", "10.01.2005", 7000)); self.assertIn("2036", self.hesap("K", "15.06.1978", "10.01.2005", 7000))
    def test_2008_sonrasi_kademe(self):          # 5510 m.28: 2035'e kadar 58/60, 2036-37'de 59/61 ... üst sınır 65
        T = {("K", 2035): 58, ("K", 2036): 59, ("K", 2039): 60, ("K", 2041): 61, ("K", 2043): 62, ("K", 2045): 63, ("K", 2047): 64, ("K", 2048): 65,
             ("E", 2035): 60, ("E", 2036): 61, ("E", 2039): 62, ("E", 2041): 63, ("E", 2043): 64, ("E", 2044): 65}
        for (c, y), yas in T.items():
            with self.subTest(cins=c, yil=y):
                self.assertEqual(self.js("([c, y]) => Y2008[7200][c].find(r => y <= r[0])[1]", [c, y]), yas)
                self.assertEqual(self.js("([c, y]) => Y2008[5400][c].find(r => y <= r[0])[1]", [c, y]), min(65, yas + 3))
    def test_donem_sinirlari(self):
        for t, d in [("08.09.1999", "EYT"), ("09.09.1999", "9 Eylül 1999"), ("30.04.2008", "9 Eylül 1999"), ("01.05.2008", "1 Mayıs 2008")]:
            with self.subTest(giris=t):
                self.hesap("E", "01.01.1980", t, 3000); self.assertIn(d, self.js("() => document.querySelector('#result .hero .k').textContent"))
    def test_prim_noktali_yazilabilir(self):     # 7.000 yazan kullanıcı 7 gün değil 7000 gün kastediyor
        self.hesap("E", "15.06.1978", "10.01.2005", "7000"); a = self.js("() => document.getElementById('result').innerText")
        self.p.fill("#prim", "7.000"); self.assertEqual(self.js("() => document.getElementById('result').innerText"), a)
    def test_eksik_prim_ay_sonu(self):           # 31 Aralık + 2 ay = 28 Şubat (3 Mart değil)
        self.assertEqual(self.js("() => { const t = addMonths(new Date(2026, 11, 31), 2); return [t.getFullYear(), t.getMonth() + 1, t.getDate()]; }"), [2027, 2, 28])


# ------------------------------------------------------------------ 4) Emekli maaşı tahmini
class EmekliMaasi(Arac):
    slug = "emekli-maasi-hesaplama"; ASG, TABAN = D(33030), D(23552)
    def hesap(self, kazanc, g1, g2, g3, yas=60, bakmakla=False, cins="E"):
        self.gir(kazanc=tr(kazanc), g1=str(g1), g2=str(g2), g3=str(g3), yas=str(yas), bakmakla=bakmakla)
        if self.js("() => !!document.getElementById('cins')"): self.gir(cins=cins)
        return self.kutular()["Kök aylık"], self.hero()
    def odenen(self, kok): return max(K(kok) * D("1.04"), self.TABAN)     # 5510 ek m.19: 23.552 TL ek ödeme DAHİL

    def test_2008_sonrasi_yuzde_2(self):         # 5510 m.29
        kok, od = self.hesap(100000, 0, 0, 9000); self.tl(kok, 100000 * D(".50")); self.tl(od, 52000)
    def test_abo_ust_sinir_90(self): self.tl(self.hesap(100000, 0, 0, 18000)[0], 90000)
    def test_2000_2008_donemi(self):             # 4447: 3600 g × %3,5; 5400 g × %2; üstü %1,5 (360 günde)
        self.tl(self.hesap(80000, 0, 9720, 0)[0], 80000 * (D(35) + 30 + 3) / 100)
    def test_2000_oncesi_kadin_50_erkek_55(self):  # 506 m.61: 5000 günde %60, her 240 gün +1, kadın 50 / erkek 55 yaş üstü her yıl +1
        self.tl(self.hesap(60000, 5480, 0, 0, yas=60, cins="K")[0], 60000 * D(".72"))
        self.tl(self.hesap(60000, 5480, 0, 0, yas=60, cins="E")[0], 60000 * D(".67"))
    def test_2000_oncesi_ust_sinir_85(self): self.tl(self.hesap(60000, 12000, 0, 0, yas=65, cins="K")[0], 51000)
    def test_karma_donem(self):
        t, k = D(8000), D(90000); g = [D(2000), D(3000), D(3000)]
        a1 = D(60 + 3000 // 240 + 5) / 100; a2 = (35 + D(4400) / 360 * 2) / 100; a3 = t / 360 * 2 / 100
        self.tl(self.hesap(k, *map(int, g), yas=60, cins="E")[0], k * (a1 * g[0] + a2 * g[1] + a3 * g[2]) / t)
    def test_alt_sinir_asgari_kazanctan(self):   # 5510 m.55: %35/%40 alt sınır, kişinin değil prime esas ALT SINIR kazancın yüzdesidir
        self.tl(self.hesap(99090, 0, 0, 5400)[0], 99090 * D(".30"))
        self.tl(self.hesap(33030, 0, 0, 5400)[0], 33030 * D(".35")); self.tl(self.hesap(33030, 0, 0, 5400, bakmakla=True)[0], 33030 * D(".40"))
    def test_en_dusuk_aylik_ek_odeme_dahil(self):
        for kz, gun in [(33030, 7200), (45000, 7200), (56000, 7200), (57000, 7200), (80000, 7200)]:
            with self.subTest(kazanc=kz):
                kok, od = self.hesap(kz, 0, 0, gun); self.tl(od, self.odenen(D(kz) * D(".40")))
    def test_kazanc_tavani(self): self.tl(self.hesap(500000, 0, 0, 9000)[0], 297270 * D(".50"))


# ------------------------------------------------------------------ 5) Kıdem ve ihbar
class Borclanma(Arac):
    """5510 m.41 (7566 s.K.): gün × seçilen günlük kazanç × (doğum %32, diğerleri %45). Giriş tarihi 360 günlük yılla geri gider."""
    slug = "askerlik-dogum-borclanmasi-hesaplama"
    def b(self, gun, asg, oran): return K(D(gun) * D(asg) / 30 * D(oran))
    def test_basindaki_tutarlar(self):           # 23–28.12.2026 haberlerindeki tutarlar
        self.assertEqual(sayi(self.hero()), D("267543.00")); k = self.kutular(); self.assertEqual(sayi(k["1 Ocak 2027 sonrası"]), D("348024.60")); self.assertEqual(sayi(k["Günlük bedel"]), D("495.45"))
        self.gir(tur="dogum"); self.assertEqual(sayi(self.hero()), D("253670.40")); self.assertEqual(sayi(self.kutular()["1 Ocak 2027 sonrası"]), D("329978.88"))
        self.gir(gun="2160"); self.assertEqual(sayi(self.kutular()["Beklemenin maliyeti"]), D("228925.44"))
    def test_formul(self):
        for tur, oran in (("askerlik", ".45"), ("dogum", ".32"), ("diger", ".45")):
            self.gir(tur=tur)
            for gun in (1, 7, 181, 540):
                with self.subTest(tur=tur, gun=gun): self.gir(gun=str(gun)); self.tl(self.hero(), self.b(gun, 33030, oran)); self.tl(self.kutular()["1 Ocak 2027 sonrası"], self.b(gun, 42966, oran))
    def test_kendi_kazanci(self):                # taban asgari ücret, tavan 9 katı; 2027'de taban yükselir
        self.gir(kazanc="ozel", brut="60.000", gun="360"); self.tl(self.hero(), self.b(360, 60000, ".45")); self.tl(self.kutular()["1 Ocak 2027 sonrası"], self.b(360, 60000, ".45"))
        self.gir(brut="10.000"); self.tl(self.hero(), self.b(360, 33030, ".45")); self.assertIn("33.030", self.js("() => document.getElementById('brutNot').textContent"))
        self.gir(brut="500.000"); self.tl(self.hero(), self.b(360, 33030 * 9, ".45")); self.tl(self.kutular()["1 Ocak 2027 sonrası"], self.b(360, 42966 * 9, ".45"))
    def test_ust_sinir_ve_bos(self):
        e = lambda: self.js("() => document.getElementById('gun-err').textContent")
        self.gir(tur="dogum", gun="3000"); self.assertIn("2.160", e()); self.tl(self.hero(), self.b(2160, 33030, ".32")); self.gir(gun=""); self.assertTrue(e()); self.assertEqual(sayi(self.hero()), 0); self.gir(gun="-5"); self.assertNotIn("NaN", self.hero())
    def test_baslangic_geri_gider(self):
        ref = lambda g, a, y, n: ((lambda t: (t % 30 + 1, t % 360 // 30 + 1, t // 360))(y * 360 + (a - 1) * 30 + min(g, 30) - 1 - n))
        AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
        for g, a, y, n in [(1, 3, 2000, 540), (1, 1, 2000, 720), (15, 6, 2001, 365), (31, 12, 1999, 90), (10, 1, 2009, 455)]:
            with self.subTest(giris=(g, a, y), gun=n):
                self.gir(giris=f"{g:02}.{a:02}.{y}", gun=str(n)); G, A, Y = ref(g, a, y, n); self.assertEqual(self.kutular()["Yeni sigorta başlangıcı"], f"{G:02} {AY[A-1]} {Y}")
    def test_eyt_gecisi(self):
        m = lambda: self.js("() => document.getElementById('result').innerText + document.getElementById('steps').innerText")
        self.gir(giris="01.03.2000", gun="540"); self.assertIn("Emeklilik grubunuz değişiyor", m()); self.assertIn("EYT", m()); self.assertIn("giris=01.09.1998", self.js("() => document.querySelector('#result a').href"))
        self.gir(gun="30"); self.assertIn("değişmiyor", m()); self.gir(gun="540", once="hayir"); self.assertIn("giriş tarihiniz değişmez", m()); self.assertNotIn("Yeni sigorta başlangıcı", self.kutular())
        self.gir(giris="08.03.2001", gun="540", once="evet"); self.assertIn("EYT", m())       # tam sınır: 8 Eylül 1999
        self.gir(giris="09.03.2001"); self.assertNotIn("EYT", m())
    def test_tarih_uyarilari(self):
        e = lambda: self.js("() => document.getElementById('giris-err').textContent")
        for v, u in (("32", "Gün"), ("0113", "Ay"), ("31022000", "Böyle bir tarih yok"), ("0101", "8 rakam"), ("01012030", "ileri")):
            with self.subTest(giris=v): self.gir(giris=v); self.assertIn(u, e())
        self.gir(giris="01032000"); self.assertEqual(self.js("() => document.getElementById('giris').value"), "01.03.2000"); self.assertEqual(e(), "")
    def test_vergi_indirimi(self):
        self.gir(dilim="0.27", gun="360"); self.tl(self.kutular()["Tahmini vergi indirimi"], self.b(360, 33030, ".45") * D(".27"))
    def test_tablolar(self):
        t = self.js("() => [...document.querySelectorAll('main .dar table')].map(t => [...t.rows].slice(1).map(r => [...r.cells].map(c => c.textContent)))")
        for satirlar, oran in zip(t, (".45", ".32")):
            for ad, x, y, f in satirlar:
                gun = int(re.search(r"\(([\d.]+) gün", ad)[1].replace(".", ""))
                with self.subTest(satir=ad): self.assertEqual((sayi(x), sayi(y)), tuple(self.b(gun, a, oran).quantize(D(1), rounding="ROUND_HALF_EVEN") for a in (33030, 42966)))

class Borclanma2027(Arac):
    slug = Borclanma.slug; bugun = "2027-01-02T09:00:00+03:00"
    def test_yeni_yil(self):
        self.assertEqual(sayi(self.hero()), D("348024.60")); self.assertNotIn("Beklemenin maliyeti", self.kutular()); self.assertNotIn("31 Aralık", self.js("() => document.querySelector('#result .hero').textContent"))

class Mtv(Arac):
    """197 s.K. m.5, 6, 10 ve geçici 8; MTV Genel Tebliği Seri No 51–58. Referans tarife tebliğ metninden ayrıca yazıldı."""
    slug = "mtv-hesaplama"; ORAN = D("1.2783")
    #            satır: 1–3    4–6    7–11   12–15  16+
    I = """5750 4010 2238 1689 593|6319 4409 2459 1861 655|6902 4807 2693 2032 706|10016 7510 4354 3077 1181|11023 8264 4794 3375 1290|12028 9012 5220 3685 1408|19472 15226 8948 5458 2113
|21251 16600 9775 5964 2307|30679 23625 13886 8264 3248|33474 25784 15147 9012 3547|46027 33413 20874 12465 4930|50217 36448 22768 13606 5378|64175 55837 34878 18758 6875|70018 60905 38053 20466 7503
|97744 87954 52976 26443 9684|106641 95940 57791 28839 10578|153684 132712 78152 34878 13886|167671 144770 85271 38053 15147|251554 188627 111714 50206 19472|274415 205781 121873 54769 21251"""
    IA = "5750 4010 2238 1689 593|10016 7510 4354 3077 1181|17705 13829 8145 4957 1917|27898 21478 12624 7510 2958|41840 30372 18977 11333 4479|58347 50754 31704 17044 6255|88859 79955 48158 24031 8813|139721 120647 71048 31704 12624|228681 171485 101555 45632 17705"
    M = "1069 799 589 362 136|2214 1676 1069 589 362|5719 3398 1676 1069 589|13876 9167 5719 4540 2214"
    II = {"minibus": "6875 4540 2214", "panelvan": "9167 5719 3398|13876 9167 5719", "kamyonet": "6163 4094 2004|12488 7234 4094|18763 15616 6163|20831 17690 8292|25036 20831 12488|31315 25036 14548"}
    oku = staticmethod(lambda t: [[int(x) for x in s.split()] for s in t.replace("\n", "").split("|")])
    GRUP = [(0, 1, 2), (3, 4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19)]     # motor/kW grubu → satır no − 1
    z = lambda self, x: int(D(x) * self.ORAN)                                                       # kuruş atılır
    kol = staticmethod(lambda yas, s=(3, 6, 11, 15): next((i for i, u in enumerate(s) if yas <= u), len(s)))
    def ilk(self): return self.js("() => document.querySelector('#result .hero').innerText + document.getElementById('steps').innerText + document.getElementById('result').innerText")
    def test_tarife_teblige_esit(self):
        t = self.js("() => MTV.t26"); self.assertEqual([s for g in t["oto"] for s in g], self.oku(self.I)); self.assertEqual([len(g) for g in t["oto"]], [len(g) for g in self.GRUP])
        self.assertEqual(t["eski"], self.oku(self.IA)); self.assertEqual(t["moto"], self.oku(self.M))
        for a, b in (("minibus", "minibus"), ("panel", "panelvan"), ("kamyon", "kamyonet")): self.assertEqual(t[a], self.oku(self.II[b]))
    def test_2025_tarifesinden_zincir(self):     # 57 Seri No'lu tebliğ (2025) × 1,1895, kuruş atılır = 2026
        o25 = self.oku("4834 3372 1882 1420 499|5313 3707 2068 1565 551|5803 4042 2264 1709 594|8421 6314 3661 2587 993|9267 6948 4031 2838 1085|10112 7577 4389 3098 1184"); m25 = self.oku("899 672 496 305 115|1862 1409 899 496 305|4808 2857 1409 899 496|11666 7707 4808 3817 1862")
        ar = lambda t: [[int(D(x) * D("1.1895")) for x in s] for s in t]
        self.assertEqual(ar(o25), self.oku(self.I)[:6]); self.assertEqual(ar(m25), self.oku(self.M))
    def test_deger_sinirlari_resmi_oranlarla(self):  # 7061 s.K. (2018) sınırları; her yıl MTV'ye uygulanan oran, yüz liranın altı atılır
        e = [40000, 70000, 100000, 125000, 250000, 400000, 475000]; s = self.js("() => MTV.esik"); self.assertEqual(s["2018"], e)
        for y, o in ((2019, "1.159"), (2020, "1.12"), (2021, "1.0911"), (2022, "1.25"), (2023, "1.615"), (2024, "1.5846"), (2025, "1.4393"), (2026, "1.1895"), (2027, self.ORAN)):
            e = [int(D(x) * D(o)) // 100 * 100 for x in e]
            with self.subTest(yil=y): self.assertEqual(s[str(y)], e)
    def test_2027_tebligi(self):                 # 59 Seri No.lu tebliğ (31.12.2026 RG 33477, 5. mük.) ve aynı akşamki haberlerde verilen tutarlar
        t = self.js("() => MTV.t27"); o = t["oto"]; self.assertTrue(self.js("() => MTV.kesin"))
        self.assertEqual(o[0], self.oku("7350 5125 2860 2159 758|8077 5636 3143 2378 837|8822 6144 3442 2597 902")); self.assertEqual(o[1], self.oku("12803 9600 5565 3933 1509|14090 10563 6128 4314 1649|15375 11520 6672 4710 1799"))
        self.assertEqual((o[2][0][0], o[8][1][0], o[8][1][1]), (24891, 350784, 263049)); self.assertEqual((t["eski"][0][1], t["eski"][8][0], t["eski"][8][4]), (5125, 292322, 22632))
        self.assertEqual((t["moto"][0][1], t["moto"][0][4], t["moto"][3][0]), (1021, 173, 17737)); self.assertEqual(t["minibus"][0], [8788, 5803, 2830]); self.assertEqual((t["panel"][0][0], t["panel"][1][0]), (11718, 17737)); self.assertEqual((t["kamyon"][0][2], t["kamyon"][5][0]), (2561, 40029))
        e = self.js("() => MTV.esik['2027']"); self.assertEqual((e[0], e[1], e[6]), (395100, 692100, 4708200))
    def test_yayimlanan_2027_rakamlari(self):    # Kasım–Aralık 2026 haberleri: 1–3 yaş, en düşük değer dilimi 7.350 ve 12.803 TL
        self.gir(model="2026", tescil="2026", hacim="0"); self.gir(deger="0"); self.assertEqual(self.hero(), "7.350 TL")
        self.gir(hacim="1"); self.gir(deger="0"); self.assertEqual(self.hero(), "12.803 TL"); k = self.kutular(); self.assertEqual(k["Ocak taksiti (son gün 1 Şubat)"], "6.401,50 TL"); self.assertEqual(k["2026 vergisi"], "10.016 TL"); self.assertEqual(k["2026'ya göre"], "+2.787 TL")
    def test_otomobil_ve_elektrikli_tum_satirlar(self):
        I = self.oku(self.I)
        for tur, bol in (("otomobil", 1), ("elektrikli", 4)):
            self.gir(tur=tur)
            for h, g in enumerate(self.GRUP):
                m = [2027, 2024, 2019, 2023, 2018, 2020, 2022, 2021, 2025][h]; yas = 2027 - m + 1
                self.gir(model=str(m), tescil=str(m), hacim=str(h))
                for d, no in enumerate(g):
                    self.gir(deger=str(d))
                    with self.subTest(tur=tur, grup=h, dilim=d): self.assertEqual(sayi(self.hero()), self.z(I[no][self.kol(yas)]) // bol)
    def test_2018_oncesi(self):                  # (I/A): değer sorulmaz
        for h, s in enumerate(self.oku(self.IA)):
            m = 2017 - h * 3; self.gir(model=str(m), tescil="0", hacim=str(h))
            with self.subTest(grup=h, model=m): self.assertEqual(sayi(self.hero()), self.z(s[self.kol(2027 - m + 1)])); self.assertFalse(self.p.is_visible("#deger"))
    def test_diger_araclar(self):
        for tur, t, sinir in [("motosiklet", self.M, (3, 6, 11, 15))] + [(k, v, (6, 15)) for k, v in self.II.items()]:
            self.gir(tur=tur); self.assertFalse(self.p.is_visible("#tescil")); self.assertFalse(self.p.is_visible("#deger")); self.assertEqual(self.p.is_visible("#hacim"), tur != "minibus")
            for h, s in enumerate(self.oku(t)):
                for m in (2027, 2025, 2024, 2022, 2021, 2017, 2016, 2013, 2012, 1999):
                    self.gir(hacim=str(h), model=str(m))
                    with self.subTest(tur=tur, grup=h, model=m): self.assertEqual(sayi(self.hero()), self.z(s[self.kol(2027 - m + 1, sinir)]))
    def test_yas_gruplari_ve_dusus_yili(self):
        AD = ["1–3 yaş", "4–6 yaş", "7–11 yaş", "12–15 yaş", "16 yaş ve üzeri"]; s = self.oku(self.IA)[1]
        for m in range(2008, 2028):
            self.gir(model=str(m), tescil=str(max(m, 2018)) if m > 2018 else "0"); k = self.kutular(); i = self.kol(2027 - m + 1)
            with self.subTest(model=m):
                self.assertEqual(k["Yaş grubu"], AD[i]); son = [4, 7, 12, 16]
                if i < 4: self.assertTrue(k["Sonraki düşüş"].startswith(str(m + son[i] - 1)), k["Sonraki düşüş"])
                else: self.assertNotIn("Sonraki düşüş", k)
                satir = self.js("() => [...document.querySelectorAll('#yasTablo tbody tr')].map(r => r.innerText)"); self.assertEqual(len(satir), 5 - i); self.assertTrue(satir[0].startswith("2027"))
    def test_yas_grubu_gecisi(self):             # 2021 model: 2026'da 6 yaş 9.012 TL → 2027'de 7 yaş 5.220 × 1,2783
        self.assertEqual(self.hero(), "6.672 TL"); k = self.kutular(); self.assertEqual((k["2026 vergisi"], k["2026'ya göre"], k["Sonraki düşüş"]), ("9.012 TL", "−2.340 TL", "2032'de 4.710 TL")); self.assertIn("7–11 yaş grubuna geçiyor", self.ilk())
        self.gir(model="2022"); self.assertNotIn("geçiyor", self.ilk())
        self.assertEqual(self.js("() => [...document.querySelectorAll('#yasTablo tbody tr')].map(r => r.cells[0].innerText)"), ["2027", "2028–2032", "2033–2036", "2037 ve sonrası"])
    def test_elektrikli_160_kw(self):            # basında Togg T10X 2026: 17.505 TL (70.018 × %25 = 17.504,50; kanun kesri atar)
        self.gir(tur="elektrikli"); self.gir(model="2024"); self.assertEqual(self.js("() => document.getElementById('hacim').selectedOptions[0].textContent"), "151–180 kW"); self.assertEqual(self.kutular()["2026 vergisi"], "17.504 TL"); self.assertEqual(sayi(self.hero()), self.z(60905) // 4); self.assertIn("%25", self.ilk())
    def test_ilk_tescil_yili_sinirlari_secer(self):
        d = lambda: self.js("() => [...document.getElementById('deger').options].map(o => o.textContent)")
        self.gir(model="2023"); self.assertEqual(self.js("() => document.getElementById('tescil').value"), "2023"); self.assertEqual(d(), ["114.000 TL'yi aşmayan", "114.000 TL'yi aşan, 199.700 TL'yi aşmayan", "199.700 TL'yi aşan"])
        self.gir(hacim="3"); self.gir(tescil="2025"); self.assertEqual(d(), ["651.700 TL'yi aşmayan", "651.700 TL'yi aşan"]); self.assertEqual(self.js("() => document.getElementById('deger').value"), "1")
        self.gir(tescil="0", model="2018"); self.assertEqual(sayi(self.hero()), self.z(12624)); self.gir(tescil="2018"); self.assertEqual(sayi(self.hero()), self.z(15147))
    def test_motor_degisince_dilim(self):
        v = lambda: self.js("() => document.getElementById('deger').value")
        self.gir(deger="0"); self.gir(hacim="0"); self.assertEqual(v(), "0"); self.gir(hacim="4"); self.assertEqual(v(), "1"); self.gir(hacim="0"); self.assertEqual(v(), "2")
    def test_uyarilar(self):
        e = lambda: self.js("() => document.getElementById('model-err').textContent")
        for v, u in (("", "4 rakam"), ("20", "4 rakam"), ("20a1", "4 rakam"), ("2028", "en fazla 2027"), ("1900", "1950")):
            with self.subTest(model=v): self.gir(model=v); self.assertIn(u, e()); self.assertEqual(self.hero(), "—")
        self.gir(model="2024", tescil="2020"); self.assertIn("önce olamaz", e()); self.gir(tescil="2023"); self.assertEqual(e(), ""); self.assertNotEqual(self.hero(), "—")
    def test_2027_tescilde_2026_vergisi_yok(self): self.gir(model="2027"); self.assertNotIn("2026 vergisi", self.kutular()); self.gir(tescil="2026"); self.assertEqual(self.kutular()["2026 vergisi"], "12.028 TL")
    def test_adres_parametreleri(self):
        self.ac("?tur=elektrikli&hacim=1&model=2023&deger=0"); self.assertEqual(sayi(self.hero()), self.z(7510) // 4)
        self.ac("?hacim=3&model=2010"); self.assertEqual(sayi(self.hero()), self.z(2958)); self.ac("?hacim=99&model=abc&tescil=1&tur=ucak&deger=9"); self.assertIn("TL", self.hero())
    def test_tahmini_ibaresi(self):              # KESIN_2027 doldurulunca kendiliğinden kalkar
        kesin = self.js("() => MTV.kesin"); m = self.js("() => document.querySelector('main').innerText.toLocaleLowerCase('tr')")
        self.assertEqual("tahmini" in m, not kesin); self.assertEqual("2027 mtv (tahmini)" in m, not kesin)
    def test_sayfadaki_tablolar(self):
        t = self.js("() => [...document.querySelectorAll('main section .dar table:not(#yasTablo)')].map(t => [...t.tBodies[0].rows].map(r => [...r.cells].map(c => c.textContent)))")
        n = lambda satirlar, bas: [[int(sayi(c)) for c in r[bas:]] for r in satirlar]; z = lambda tt: [[self.z(x) for x in s] for s in tt]; I = self.oku(self.I)
        self.assertEqual(n(t[0], 2), z(I)); self.assertEqual(n(t[2], 1), z(self.oku(self.IA))); self.assertEqual(n(t[3], 2), [[self.z(x) // 4 for x in s[:3]] for s in I]); self.assertEqual(n(t[4], 1), z(self.oku(self.M)))
        self.assertEqual(n(t[5], 1), z(self.oku(self.II["minibus"]) + self.oku(self.II["panelvan"]) + self.oku(self.II["kamyonet"])[:2])); self.assertEqual(len(t[1]), 10)

class MtvYeniYil(Arac):
    slug = Mtv.slug; bugun = "2027-01-02T09:00:00+03:00"
    def test_yilbasinda_ayni_sonuc(self): self.assertEqual(self.hero(), "6.672 TL")

class Kidem(Arac):
    slug = "kidem-tazminati-hesaplama"
    def hesap(self, giris, cikis, brut="50.000", ek="0", fesih="isveren", dilim="0.15"):
        self.gir(brut=brut, ek=ek, fesih=fesih, dilim=dilim, giris=giris, cikis=cikis); return self.kutular()
    def test_tam_yil(self):
        k = self.hesap("01.01.2016", "31.12.2025"); self.assertEqual(k["Çalışma süresi"], "10 yıl 0 ay 0 gün")
        self.tl(k["Net kıdem tazminatı"], 500000 - K(500000 * D(".00759")))
    def test_2027_tavani_aciklanmadi_uyarisi(self):   # yeni tavan TAVAN'a eklenince bu test güncellenir
        u = lambda: self.js("() => document.getElementById('uyari').innerText")
        self.hesap("01.01.2020", "31.12.2026", brut="200.000"); self.assertNotIn("açıklanacak", u())
        self.hesap("01.01.2020", "01.01.2027", brut="200.000"); self.assertIn("73.729,87", u()); self.assertIn("artabilir", u())
        self.hesap("01.01.2020", "01.01.2027", brut="50.000"); self.assertIn("sonuç değişmez", u())
        self.hesap("01.01.2020", "01.01.2027", brut="50.000", fesih="istifa"); self.assertNotIn("açıklanacak", u())
    def test_tavan_donemleri(self):              # Hazine ve Maliye Bakanlığı genelgeleri
        for cikis, tavan in [("31.12.2026", "73729.87"), ("30.06.2026", "64948.77"), ("31.12.2025", "53919.68"), ("30.06.2025", "46655.43"), ("31.12.2024", "41828.42")]:
            with self.subTest(cikis=cikis):
                g = "01.01.2020" if cikis.startswith("31.12") else "01.07.2019"; yil = int(cikis[-4:]) - int(g[-4:]) + (1 if cikis.startswith("31.12") else 0)
                b = K(D(tavan) * yil); self.tl(self.hesap(g, cikis, brut="200.000")["Net kıdem tazminatı"], b - K(b * D(".00759")))
    def test_yil_ay_gun(self):
        k = self.hesap("15.03.2020", "24.09.2026"); self.assertEqual(k["Çalışma süresi"], "6 yıl 6 ay 10 gün")
        b = K(D(50000) * 6) + K(D(50000) * 6 / 12) + K(D(50000) * 10 / 365); self.tl(k["Net kıdem tazminatı"], b - K(b * D(".00759")))
    def test_ay_sonu_girisi_negatif_gun_vermez(self):
        for g, c in [("31.01.2025", "28.02.2026"), ("30.01.2024", "28.02.2026"), ("31.08.2024", "30.09.2026"), ("31.12.2023", "01.03.2026")]:
            with self.subTest(giris=g, cikis=c): self.assertNotIn("-", self.hesap(g, c)["Çalışma süresi"])
    def test_bir_yil_sarti(self):
        self.assertEqual(self.hesap("02.01.2026", "31.12.2026")["Net kıdem tazminatı"], "—"); self.assertNotEqual(self.hesap("01.01.2026", "31.12.2026")["Net kıdem tazminatı"], "—")
    def test_ihbar_sureleri(self):               # 4857 m.17: <6 ay 2 hafta; 6 ay–1,5 yıl 4; 1,5–3 yıl 6; 3 yıldan FAZLA 8
        for c, gun in [("29.06.2023", 14), ("30.06.2023", 28), ("30.06.2024", 28), ("01.07.2024", 42), ("31.12.2025", 42), ("01.01.2026", 56)]:
            with self.subTest(cikis=c):
                b = K(D(50000) / 30 * gun); self.tl(self.hesap("01.01.2023", c)["Net ihbar tazminatı"], b - K(b * D(".15")) - K(b * D(".00759")))
    def test_istifa_ve_hakli_fesih(self):
        k = self.hesap("01.01.2016", "31.12.2025", fesih="istifa"); self.assertEqual((k["Net kıdem tazminatı"], k["Net ihbar tazminatı"]), ("—", "—"))
        secenek = self.js("() => [...document.getElementById('fesih').options].map(o => o.value)"); hakli = [s for s in secenek if s not in ("isveren", "isveren-ihbarli", "istifa")]
        for f in hakli + ["isveren-ihbarli"]:
            k = self.hesap("01.01.2016", "31.12.2025", fesih=f); self.assertNotEqual(k["Net kıdem tazminatı"], "—"); self.assertEqual(k["Net ihbar tazminatı"], "—")


# ------------------------------------------------------------------ 6) Kredi
class Kredi(Arac):
    slug = "kredi-hesaplama"
    def test_taksit(self):
        for tur, P, f, n in [("ihtiyac", 100000, "2.99", 12), ("ihtiyac", 400000, "3.40", 24), ("tasit", 750000, "3.5", 36), ("konut", 3000000, "2.5", 120), ("ihtiyac", 60000, "0", 12)]:
            with self.subTest(tur=tur, tutar=P):
                r = D(f) / 100 * (1 if tur == "konut" else D("1.30")); t = D(P) * r * (1 + r) ** n / ((1 + r) ** n - 1) if r else D(P) / n
                self.ac(f"?tutar={P}&tur={tur}&vade={n}&faiz={f}")
                if f == "0": self.js("() => { sen[0].faiz = 0; calc(); }")
                self.tl(self.hero(), t)
    def test_odeme_plani_kapaniyor(self):
        r = self.js("() => { const r = hesapla({tutar: 250000, faiz: 3.59, vade: 36, tur: 'ihtiyac', ucret: 1250}); return {ap: r.plan.reduce((a, x) => a + x.anapara, 0), kalan: r.plan[35].kalan, top: r.taksit*36, par: 250000 + r.topFaiz + r.topKkdf + r.topBsmv, kk: r.topKkdf / r.topFaiz}; }")
        self.assertAlmostEqual(r["ap"], 250000, 4); self.assertAlmostEqual(r["kalan"], 0, 4); self.assertAlmostEqual(r["top"], r["par"], 2); self.assertAlmostEqual(r["kk"], .15, 8)
    def test_tahsis_ucreti_binde_5(self): self.assertEqual(self.js("() => hesapla({tutar: 100000, faiz: 3, vade: 12, tur: 'ihtiyac', ucret: 9999}).ucret"), 500)
    def test_noktali_faiz(self):                 # 2.99 yazılırsa %299 değil %2,99
        self.p.fill("#sen0 .f:nth-of-type(3) input", "2.99"); self.p.keyboard.press("Tab"); r = D("0.0299") * D("1.30")
        self.tl(self.hero(), 100000 * r * (1 + r) ** 12 / ((1 + r) ** 12 - 1))


# ------------------------------------------------------------------ 7) Mevduat
class Mevduat(Arac):
    slug = "mevduat-faizi-hesaplama"
    def test_net_getiri_ve_stopaj(self):         # 10041 s. CB Kararı
        for tur, gun, s in [("tl", 32, ".175"), ("tl", 180, ".175"), ("tl", 181, ".15"), ("tl", 365, ".15"), ("tl", 366, ".10"), ("doviz", 92, ".25"), ("altin", 92, ".15")]:
            with self.subTest(tur=tur, gun=gun):
                net = D(250000) * 40 / 100 * gun / 365 * (1 - D(s)); self.js("([t, g]) => { sen = [{tutar: 250000, faiz: 40, gun: g, tur: t}]; render(); }", [tur, gun]); self.tl(self.hero(), net)
    def test_bilesik_yillik(self):
        d = D(40) / 100 * 32 / 365 * D(".825"); y = self.js("() => hesapla({tutar: 100000, faiz: 40, gun: 32, tur: 'tl'}).yillikBilesik")
        self.assertAlmostEqual(y, float(1 + d) ** (365 / 32) - 1, 10)


# ------------------------------------------------------------------ 8) Kira
class Kira(Arac):
    slug = "kira-artis-hesaplama"
    def sec(self, ay, **a): i = self.js("a => ORANLAR.findIndex(r => r[0] === a)", ay); self.gir(ay=str(i), **a)
    def test_yasal_tavan(self):
        for ay, o in [("Aralık 2026", "31.13"), ("Kasım 2026", "31.23"), ("Temmuz 2026", "32.03"), ("Ocak 2026", "34.88")]:
            with self.subTest(ay=ay): self.sec(ay, kira="20.000", tur="tufe12", sozlesme=""); self.tl(self.hero(), 20000 * (1 + D(o) / 100))
    def test_sozlesme_orani_dusukse_o_uygulanir(self): self.sec("Aralık 2026", kira="20.000", tur="tufe12", sozlesme="25"); self.tl(self.hero(), 25000)
    def test_tavan_asilamaz(self):               # TBK 344
        self.sec("Aralık 2026", kira="20.000", tur="ozel", ozel="50", sozlesme=""); self.tl(self.hero(), 20000 * D("1.3113"))
        self.sec("Aralık 2026", kira="20.000", tur="tufe12", sozlesme="40"); self.tl(self.hero(), 20000 * D("1.3113"))
    def test_aciklanmamis_ay(self): self.sec("Ocak 2027", kira="20.000", tur="tufe12"); self.assertIn("henüz açıklanmadı", self.hero())
    def test_yillik_tufe_tablosu_tam(self): self.assertEqual(self.js("() => ORANLAR.slice(1).filter(r => r.some(x => x === null)).map(r => r[0])"), [])


# ------------------------------------------------------------------ 9) Yıllık izin
class Izin(Arac):
    slug = "yillik-izin-hesaplama"
    def hesap(self, giris, yas="35", kullanilan="0", yeralti="0", brut="60.000"):
        self.gir(yas=yas, kullanilan=kullanilan, yeralti=yeralti, brut=brut, giris=giris); return self.kutular()
    def test_kidem_basamaklari(self):            # 4857 m.53: 1–5 yıl (5 dahil) 14; 5'ten fazla 15'ten az 20; 15 (dahil) ve üstü 26
        for y, g in [(1, 14), (5, 14), (6, 20), (14, 20), (15, 26), (25, 26)]:
            with self.subTest(yil=y): self.assertEqual(self.hesap(f"24.12.{2026 - y}")["Bu yılki izin hakkı"], f"{g} gün")
    def test_yas_siniri_18_ve_50_dahil(self):    # "onsekiz ve daha küçük", "elli ve daha yukarı" en az 20 gün
        for yas, g in [("18", 20), ("19", 14), ("49", 14), ("50", 20), ("55", 20)]:
            with self.subTest(yas=yas): self.assertEqual(self.hesap("24.12.2025", yas=yas)["Bu yılki izin hakkı"], f"{g} gün")
    def test_yas_her_hak_edis_yilinda_ayri(self):  # 52 yaşında, 4 yıllık: 49 yaşındaki ilk hak 14, sonraki üçü 20
        self.assertEqual(self.hesap("24.12.2022", yas="52")["Toplam hak edilen"], "74 gün")
    def test_toplam_ve_ucret(self):              # 8 dolu yıl: 5×14 + 3×20 = 130; 40 kullanılmış → 90 gün
        k = self.hesap("15.03.2018", kullanilan="40"); self.assertEqual((k["Toplam hak edilen"], self.hero()), ("130 gün", "90 iş günü")); self.tl(k["Kullanılmayan izin ücreti"], 60000 / D(30) * 90)
    def test_yer_alti(self): self.assertEqual(self.hesap("24.12.2024", yeralti="4")["Bu yılki izin hakkı"], "18 gün")
    def test_yil_dolmadan_hak_yok(self): self.hesap("25.12.2025"); self.assertIn("Aralık 2026", self.hero())


# ------------------------------------------------------------------ 10) Fazla mesai
class Mesai(Arac):
    slug = "fazla-mesai-hesaplama"
    def test_kalemler(self):                     # 4857 m.41, 46, 47
        self.gir(brut="45.000", haftalik="45", fazla="10", fazlaSure="4", haftaTatili="1", genelTatil="2"); k = self.kutular()
        self.tl(k["Fazla çalışma (%50)"], 3000); self.tl(k["Fazla süreli (%25)"], 1000); self.tl(k["Hafta tatili"], 2250); self.tl(k["Genel tatil"], 3000); self.tl(self.hero(), 9250)
    def test_asgari_ucret_saati(self): self.gir(brut="33.030", fazla="1", fazlaSure="0"); self.tl(self.hero(), "220.20")
    def test_yarim_saat_nokta_ve_virgul(self):
        for v in ["7,5", "7.5"]:
            with self.subTest(yazim=v): self.gir(brut="45.000", fazla=v, fazlaSure="0"); self.tl(self.hero(), 2250)
    def test_haftalik_sure_alani_etkili(self):   # 45'ten az sürede alternatif bölen (haftalık × 5) bilgisi görünmeli
        self.gir(brut="45.000", haftalik="40", fazla="0", fazlaSure="8"); self.tl(self.hero(), 2000)
        m = self.js("() => document.getElementById('steps').innerText"); self.assertIn("40 × 5 = 200", m); self.assertIn("2.250,00 TL", m)
        self.gir(haftalik="45"); self.assertNotIn("× 5 =", self.js("() => document.getElementById('steps').innerText"))


# ------------------------------------------------------------------ 11) İşsizlik maaşı
class Issizlik(Arac):
    slug = "issizlik-maasi-hesaplama"; asg = D(33030)
    def test_taban_tavan_ve_oran(self):          # 4447 m.50: %40; tavan brüt asgarinin %80'i; damga ‰7,59
        for b in ["33030", "45000", "66060", "150000"]:
            with self.subTest(brut=b):
                o = min(D(b) * D(".40"), self.asg * D(".80")); self.gir(brut=tr(b), prim="1080"); self.tl(self.hero(), o * (1 - D(".00759")))
    def test_resmi_rakamlar_2026(self):
        self.gir(brut="33.030"); self.tl(self.hero(), "13111.72"); self.gir(brut="200.000"); self.tl(self.hero(), "26223.44")
    def test_sure(self):
        for p, g in [("600", 180), ("899", 180), ("900", 240), ("1079", 240), ("1080", 300)]:
            with self.subTest(prim=p): self.gir(prim=p); self.assertEqual(self.kutular()["Süre"], f"{g} gün")
    def test_hak_dogmayan_haller(self):
        self.gir(prim="599"); self.assertIn("hakkı doğmuyor", self.hero()); self.gir(prim="900", kesintisiz="0"); self.assertIn("hakkı doğmuyor", self.hero())
        self.gir(kesintisiz="1"); self.js("() => { document.getElementById('fesih').selectedIndex = 2; calc(); }"); self.assertIn("hakkı doğmuyor", self.hero())

class Issizlik2027(Arac):                         # 1 Ocak 2027'de araç kendiliğinden yeni asgari ücrete geçer
    slug = "issizlik-maasi-hesaplama"; bugun = "2027-01-01T00:05:00+03:00"
    def test_yeni_tavan(self): self.gir(brut="200.000"); self.tl(self.hero(), D(42966) * D(".80") * (1 - D(".00759")))


# ------------------------------------------------------------------ 12) Enflasyon / alım gücü
ENF = {2016: "8.53", 2017: "11.92", 2018: "20.30", 2019: "11.84", 2020: "14.60", 2021: "36.08", 2022: "64.27", 2023: "64.77", 2024: "44.38", 2025: "30.89", 2026: "28.94"}

class Enflasyon(Arac):
    slug = "enflasyon-hesaplama"
    def test_ileri(self): self.gir(tutar="1.000", bas="2015", bit="2026"); self.tl(self.hero(), 1000 * bilesik(*ENF.values()))
    def test_geri(self): self.gir(tutar="10.000", bas="2026", bit="2020"); self.tl(self.hero(), 10000 / bilesik(*[ENF[y] for y in range(2021, 2027)]))
    def test_tek_yil(self): self.gir(tutar="100", bas="2024", bit="2025"); self.tl(self.hero(), "130.89")
    def test_ayni_yil(self): self.gir(tutar="500", bas="2020", bit="2020"); self.tl(self.hero(), 500)
    def test_tufe_verileri_birbiriyle_tutarli(self):  # Ocak–Kasım birikimli × Aralık 2025 ≈ Kasım yıllığı %30,08 (Aralık 2025 aylık %0,89)
        self.assertAlmostEqual(float((bilesik("28.94", "0.89") - 1) * 100), 30.08, delta=0.02)


# ------------------------------------------------------------------ Ortak: sayı okuma
class SayiOkuma(Arac):
    slug = "maas-hesaplama"
    def test_tum_araclarda_parseTR(self):
        B = {"50.000": 50000, "50000": 50000, "1.234.567,89": 1234567.89, "2,99": 2.99, "2.99": 2.99, "7.5": 7.5, "0.79": 0.79, "36.521,10": 36521.10, "": 0, "abc": 0}
        for s in ["maas-hesaplama", "ocak-2027-zam-hesaplama", "emekli-maasi-hesaplama", "kidem-tazminati-hesaplama", "kredi-hesaplama", "mevduat-faizi-hesaplama",
                  "kira-artis-hesaplama", "yillik-izin-hesaplama", "fazla-mesai-hesaplama", "issizlik-maasi-hesaplama", "enflasyon-hesaplama", "askerlik-dogum-borclanmasi-hesaplama", "mtv-hesaplama"]:
            self.p.goto(ADRES + s + "/")
            for g, b in B.items():
                with self.subTest(arac=s, girdi=g): self.assertAlmostEqual(self.js("g => parseTR(g)", g), b, 6)


if __name__ == "__main__":
    unittest.main()
