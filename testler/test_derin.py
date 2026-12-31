"""İkinci katman: rastgele karşılaştırma, bozuk giriş, sayfalar arası dolu bağlantılar, hazır sayfaların tabloları, metin içi ekler.

Kullanım:  python3 -m unittest testler.test_derin
"""
import datetime as dt, html, random, re, unittest
from decimal import Decimal as D
from testler import test_araclar as T
from testler.test_araclar import K, KOK, bilesik, bordro, sayi, tr

setUpModule, tearDownModule = T.setUpModule, T.tearDownModule
SITE = KOK / "site"
ARACLAR = ["maas-hesaplama", "ocak-2027-zam-hesaplama", "ne-zaman-emekli-olurum", "emekli-maasi-hesaplama", "kidem-tazminati-hesaplama", "kredi-hesaplama",
           "mevduat-faizi-hesaplama", "kira-artis-hesaplama", "yillik-izin-hesaplama", "fazla-mesai-hesaplama", "issizlik-maasi-hesaplama", "enflasyon-hesaplama", "askerlik-dogum-borclanmasi-hesaplama", "mtv-hesaplama"]
BUGUN = dt.date(2026, 12, 24)
g_ = lambda d: d.strftime("%d.%m.%Y")

def ay_ekle(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12); m += 1
    son = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1)).day
    return dt.date(y, m, min(d.day, son))


# ================================================================== A) Rastgele karşılaştırma (tohum sabit)
class RastgeleMaas(T.Maas):
    def test_rastgele(self):
        r = random.Random(1)
        for _ in range(60):
            b = K(D(r.uniform(33030, 600000)))
            with self.subTest(brut=b): self.gir(amount=tr(b)); self.assertEqual(self.aylar(), bordro(b))

class RastgeleKidem(T.Kidem):
    def test_rastgele(self):
        r = random.Random(2); TV = [("2026-07-01", "73729.87"), ("2026-01-01", "64948.77"), ("2025-07-01", "53919.68"), ("2025-01-01", "46655.43"), ("2024-07-01", "41828.42"), ("2024-01-01", "35058.58"), ("2023-07-01", "23489.83"), ("2023-01-01", "19982.83")]
        for _ in range(80):
            c = dt.date(2023, 1, 1) + dt.timedelta(r.randrange(1450)); g = c - dt.timedelta(r.randrange(30, 12000)); b = K(D(r.uniform(20000, 150000))); ek = K(D(r.choice([0, 3500, 12000])))
            bitis = c + dt.timedelta(1); n = 0
            while ay_ekle(g, n + 1) <= bitis: n += 1
            y, m, gun = n // 12, n % 12, (bitis - ay_ekle(g, n)).days; tv = D(next(t for s, t in TV if c.isoformat() >= s)); esas = min(b + ek, tv)
            with self.subTest(giris=g, cikis=c, brut=b):
                k = self.hesap(g_(g), g_(c), brut=tr(b), ek=tr(ek)); self.assertEqual(k["Çalışma süresi"], f"{y} yıl {m} ay {gun} gün")
                if y: t = K(esas * y) + K(esas * m / 12) + K(esas * gun / 365); self.tl(k["Net kıdem tazminatı"], t - K(t * D(".00759")))
                else: self.assertEqual(k["Net kıdem tazminatı"], "—")
                yil = y + m / 12 + gun / 365; ig = 14 if yil < .5 else 28 if yil <= 1.5 else 42 if yil <= 3 else 56
                i = K((b + ek) / 30 * ig); self.tl(k["Net ihbar tazminatı"], i - K(i * D(".15")) - K(i * D(".00759")))

class RastgeleEmeklilik(T.Emeklilik):
    AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
    E = ["1980-11-23", "1982-05-23", "1983-11-23", "1985-05-23", "1986-11-23", "1988-05-23", "1989-11-23", "1991-05-23", "1992-11-23", "1994-05-23", "1995-11-23", "1997-05-23", "1998-11-23"]
    Kd = [f"{y}-05-23" for y in range(1985, 1998)]
    def beklenen(self, c, dogum, giris, prim):
        yil = lambda d, n: ay_ekle(d, 12 * n); pr = lambda gerek: BUGUN if prim >= gerek else ay_ekle(BUGUN, -(-(gerek - prim) // 30))
        bas = yil(dogum, 18) if giris > dt.date(1981, 4, 1) and giris < yil(dogum, 18) else giris
        if giris <= dt.date(1999, 9, 8):
            gerek = 5000 + 75 * sum(giris.isoformat() > s for s in (self.E if c == "E" else self.Kd)); kademe = (("2002-05-23", 50, 55), ("2005-05-23", 52, 56), ("2008-05-23", 54, 57), ("2011-05-23", 56, 58), ("2014-05-23", 58, 59), ("9999", 58, 60))
            son = max(yil(bas, 15), yil(dogum, 55 if c == "E" else 50), pr(3600))     # 506 geçici 81/C; 3.600'ün dolduğu gün bilinmiyorsa en geç: bugün
            yas = next((e if c == "E" else k) for s, k, e in kademe if son.isoformat() <= s)
            return min(max(yil(bas, 25 if c == "E" else 20), pr(gerek)), max(son, yil(dogum, yas)))
        if giris <= dt.date(2008, 4, 30):
            yas = yil(dogum, 60 if c == "E" else 58); return min(max(yas, pr(7000)), max(yas, yil(bas, 25), pr(4500)))
        s = []
        for gerek, ek in ((7200, 0), (5400, 3)):
            t = pr(gerek); s.append(max(t, yil(dogum, min(65, (60 if c == "E" else 58) + ek + max(0, (t.year - 2034) // 2)))))
        return min(s)
    def test_rastgele(self):
        r = random.Random(3)
        for _ in range(150):
            giris = dt.date(1978, 1, 1) + dt.timedelta(r.randrange(17500)); dogum = dt.date(giris.year - r.randrange(15, 35), r.randrange(1, 13), r.randrange(1, 29)); c = r.choice("EK"); prim = r.randrange(0, 9000)
            if (giris - dogum).days < 14 * 366: continue
            with self.subTest(cins=c, dogum=dogum, giris=giris, prim=prim):
                v = self.hesap(c, g_(dogum), g_(giris), prim); b = self.beklenen(c, dogum, giris, prim)
                if b <= BUGUN: self.assertIn("Şartlarınız dolmuş", v)
                else: self.assertIn(f"{b.day:02d} {self.AYLAR[b.month - 1]} {b.year}", v)

class RastgeleIzin(T.Izin):
    def test_rastgele(self):
        r = random.Random(4)
        for _ in range(60):
            g = BUGUN - dt.timedelta(r.randrange(100, 12000)); yas = r.randrange(18 + (BUGUN - g).days // 365, 66); kul = r.randrange(0, 60); n = 0; top = 0
            while ay_ekle(g, 12 * (n + 1)) <= BUGUN: n += 1
            for y in range(1, n + 1):
                a = yas - (n - y); h = 14 if y <= 5 else 20 if y < 15 else 26; top += max(h, 20) if a <= 18 or a >= 50 else h
            with self.subTest(giris=g, yas=yas): self.assertEqual(self.hesap(g_(g), yas=str(yas), kullanilan=str(kul))["Toplam hak edilen"], f"{top} gün")


# ================================================================== B) Bozuk ve uç girişler
class BozukGiris(T.Arac):
    slug = "maas-hesaplama"
    def test_nan_undefined_eksi_yok(self):
        for s in ARACLAR:
            self.p.goto(T.ADRES + s + "/"); n = self.js("() => document.querySelectorAll('main input').length")
            for v in ["", "0", "-5", "abc", "1", "999999999999", "0,01", "%50", "50.000 TL"]:
                for i in range(n):
                    with self.subTest(arac=s, alan=i, girdi=v):
                        eski, metin = self.js("""([i, v]) => { const e = document.querySelectorAll('main input')[i]; if (!e || e.type === 'checkbox') return ['', ''];
                            const id = e.id || i, eski = e.value; e.value = v; for (const o of ['input', 'change', 'blur']) e.dispatchEvent(new Event(o, {bubbles: true}));
                            const t = [...document.querySelectorAll('#result, #sonuc, #tiles, #steps, #sonucCubuk, #baglam')].map(x => x.innerText).join(' ');
                            const f = document.querySelectorAll('main input')[i]; f.value = eski; for (const o of ['input', 'change']) f.dispatchEvent(new Event(o, {bubbles: true})); return [eski, t]; }""", [i, v])
                        self.assertIsNone(re.search(r"NaN|undefined|Infinity|∞|\bnull\b", metin), metin[:200])
                        self.assertIsNone(re.search(r"(?<![\d.,)] )(?<![\d)])-\d[\d.]*,\d\d TL", metin), "eksi tutar: " + metin[:200])


# ================================================================== C) Dolu gelen bağlantılar
class AracMetni(T.Arac):
    slug = "maas-hesaplama"
    def test_araclarin_urettigi_metinde_ekler(self):
        for s in ARACLAR:
            self.p.goto(T.ADRES + s + "/"); m = self.js("() => document.querySelector('main').innerText")
            with self.subTest(arac=s): self.assertEqual(ek_yanlis(m), set())
        self.p.goto(T.ADRES + "kira-artis-hesaplama/")
        for i in range(1, 13):
            self.gir(ay=str(i), tur="ozel", ozel="60"); m = self.js("() => document.querySelector('main').innerText")
            with self.subTest(ay=i): self.assertEqual(ek_yanlis(m), set())
    def test_kredi_vade_ust_siniri(self):
        self.p.goto(T.ADRES + "kredi-hesaplama/?tutar=100000&vade=999999999&faiz=3"); self.assertEqual(self.js("() => sen[0].vade"), 360)
        self.p.fill("#sen0 .f:nth-of-type(4) input", "50000"); self.p.keyboard.press("Tab"); self.assertEqual(self.js("() => sen[0].vade"), 360); self.assertIn("TL", self.hero())

class Baglantilar(T.Arac):
    slug = "maas-hesaplama"
    def alanlar(self): return self.js("() => ({...Object.fromEntries([...document.querySelectorAll('main input[id], main select[id]')].map(e => [e.id, e.value])), _sen: typeof sen !== 'undefined' ? sen[0] : null, _ay: (document.getElementById('ay') || {selectedOptions: [{}]}).selectedOptions[0].textContent, _dir: typeof dir !== 'undefined' ? dir : ''})")
    def dogrula(self, url):
        from urllib.parse import parse_qsl, urlsplit
        self.p.goto(T.ADRES + url.lstrip("/")); a = self.alanlar(); s = urlsplit(url).path.strip("/"); n = lambda x: float(sayi(str(x)))
        for k, v in parse_qsl(urlsplit(url).query):
            if k in ("giris", "dogum"): self.assertEqual(a[k], v)
            elif k == "ay": self.assertEqual(a["_ay"], v)
            elif k == "grup": self.assertEqual(self.js("() => grup"), v)
            elif k == "yil" and s == "maas-hesaplama": self.assertEqual(a["year"], v)
            elif k == "yil": self.assertTrue(self.js("() => document.querySelector('#tiles').innerText").startswith("") and f"{v} yıl 0 ay" in self.js("() => document.querySelector('#tiles').innerText"), f"{v} yıl açılmıyor")
            elif a["_sen"]: self.assertEqual(str(a["_sen"][k]), str(type(a["_sen"][k])(float(v)) if not isinstance(a["_sen"][k], str) else v))
            elif not re.search(r"\d", v): self.assertEqual(a[k], v)
            elif s == "maas-hesaplama": self.assertAlmostEqual(n(a["amount"]), float(v), 2); self.assertEqual(a["_dir"], k)
            else: self.assertAlmostEqual(n(a[k]), float(v), 2)
    def test_hazir_sayfalardaki_baglantilar(self):
        hepsi = {html.unescape(h) for f in SITE.rglob("index.html") for h in re.findall(r"""href=['"](/[^'"$]*\?[^'"$]*)""", f.read_text(encoding="utf-8")) if "${" not in h}
        self.assertGreater(len(hepsi), 100)
        for u in sorted(hepsi):
            with self.subTest(url=u): self.dogrula(u)
    def test_devam_edin_zinciri(self):
        for s in ARACLAR:
            self.p.goto(T.ADRES + s + "/"); u = self.js("() => [...document.querySelectorAll('#zincir a')].map(a => a.getAttribute('href'))"); self.assertTrue(u, s + ": zincir yok")
            for h in u:
                with self.subTest(arac=s, url=h):
                    if "?" in h: self.dogrula(h)
                    else: self.assertTrue((SITE / h.strip("/") / "index.html").is_file())


# ================================================================== D) Hazır sayfaların tabloları
def tablolar(yol):
    s = (SITE / yol / "index.html").read_text(encoding="utf-8"); m = s[s.index("<main"):s.index("</main>")]
    metin = lambda x: html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<br>.*", "", x, flags=re.S))).strip()
    return [[[metin(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)] for t in re.findall(r"<table[^>]*>(.*?)</table>", m, re.S)]
def sayfalar(on, desen): return sorted((f.name, *re.fullmatch(desen, f.name).groups()) for f in (SITE / on).iterdir() if re.fullmatch(desen, f.name))

class TefeTufe(unittest.TestCase):
    """Tek veri kaynağı (tefe_tufe.VERI) ile sitedeki diğer tablolar aynı mı, endeks hesabı resmî oranı veriyor mu?"""
    def test_veriler_birbiriyle_ayni(self):
        import tefe_tufe as t, sayfalar as s, yilbasi as y
        v = {t.sonraki(r[0]): r for r in t.VERI}
        for ay, _, t12, ty, u12, veri in s.KIRA:
            if t12 is None: continue
            with self.subTest(ay=ay): self.assertEqual((t12, u12, veri), (v[ay][3], v[ay][6], v[ay][0])); self.assertIn(ty, (None, v[ay][2]))
        js = dict((a, (float(x), float(b), float(c))) for a, x, b, c in re.findall(r'\["(\S+ \d{4})",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)\]', (SITE.parent / "kira-artis-hesaplama.html").read_text(encoding="utf-8")))
        self.assertEqual(js, {a: (r[3], r[2], r[6]) for a, r in v.items()})
        for ad, o in y.TUFE: self.assertEqual(next(r[1] for r in t.VERI if r[0].startswith(ad) and r[0] != "Aralık 2025"), o)
    def test_yilbasindan_beri(self):             # aylık oranların zinciri bültendeki birikimli orana çıkmalı
        import tefe_tufe as t
        for sut, bek in ((1, t.YILBASI[0]), (4, t.YILBASI[1])):
            k = 1.0
            for r in t.VERI:
                if r[0].endswith(t.VERI[-1][0][-4:]): k *= 1 + r[sut] / 100
            self.assertAlmostEqual((k - 1) * 100, bek, delta=0.05)
    def test_ortalama_2025_endeksi_100(self):    # TÜFE 2025=100: Ocak tavanı = 2026 endeks ortalaması / 100; Kasım 2026 endeksi 142,33
        import tefe_tufe as t
        ara = 142.33 / 1.2894; e = ara; idx = []
        for r in t.VERI[1:12]: e *= 1 + r[1] / 100; idx.append(e)
        for x in (0.5, 1.0, 2.0): self.assertAlmostEqual(t.senaryo(x)[1], (sum(idx) + idx[-1] * (1 + x / 100)) / 12 - 100, delta=0.02)
    def test_sayfa(self):
        m = tablolar("tefe-tufe-oranlari"); self.assertEqual([sayi(c) for c in m[0][4][1:]], [D("31.13"), D("27.89")]); self.assertEqual(len(m[2]), 13); self.assertEqual(len(m[3]), 13)
    def test_rehber_yazilarina_baglanti(self):   # her yazıya en az 10 sayfadan bağlantı
        say = {}
        for f in SITE.rglob("index.html"):
            for h in set(re.findall(r"/rehber/([a-z-]+)/[\"']", f.read_text(encoding="utf-8"))): say[h] = say.get(h, 0) + 1
        for d in (SITE / "rehber").iterdir():
            if d.is_dir():
                with self.subTest(yazi=d.name): self.assertGreaterEqual(say.get(d.name, 0), 10)
def yil_bordro(b, yeni): return bordro(b, D(42966), T.DILIM27) if yeni else bordro(b)   # 2027 asgarisinin altındaki sayfalar 2026 hesabıyla kalır
class HazirSayfalar(unittest.TestCase):
    def test_brut_sayfalari(self):
        L = sayfalar("maas-hesaplama", r"(\d+)-tl-brut-maas-net-ne-kadar"); self.assertGreater(len(L), 15)
        for ad, b in L:
            with self.subTest(sayfa=ad):
                ay = next(t for t in tablolar("maas-hesaplama/" + ad) if t[0][0] == "Ay"); B = yil_bordro(b, D(b) >= 42966); self.assertEqual([sayi(r[5]) for r in ay[1:13]], B); self.assertEqual(sayi(ay[13][5]), sum(B))
                h = (SITE / "maas-hesaplama" / ad / "index.html").read_text(encoding="utf-8"); self.assertIn("(2027)" if D(b) >= 42966 else "(2026)", h[:h.index("</title>")])
    def test_net_sayfalari(self):
        for ad, n in sayfalar("maas-hesaplama", r"net-(\d+)-tl-maas-brut-ne-kadar"):
            with self.subTest(sayfa=ad):
                h = (SITE / "maas-hesaplama" / ad / "index.html").read_text(encoding="utf-8"); b = [sayi(x) for x in re.findall(r"([\d.]+,\d\d) TL", h[h.index("<main"):])]
                self.assertTrue(0 <= yil_bordro(b[0], D(n) >= D("36521.10"))[0] - D(n) <= D("0.02"), f"Ocak brütü yanlış: {b[0]}")
    def test_brut_net_tablosu(self):
        t = tablolar("maas-hesaplama/brut-net-maas-tablosu")[0]
        for r in t[1:]:
            b = yil_bordro(sayi(r[0]), True); e = bordro(sayi(r[0]))
            with self.subTest(brut=r[0]): self.assertEqual((sayi(r[1]), sayi(r[2])), (b[0], b[11])); self.assertAlmostEqual(float(sayi(r[3])), float(sum(b) / 12), 1); self.assertAlmostEqual(float(sayi(r[4])), float(sum(e) / 12), 1)
        self.assertGreater(len(t), 15)
    def test_rehber_ornegi_aracla_ayni(self):
        h = (SITE / "rehber/brutten-nete-maas-nasil-hesaplanir/index.html").read_text(encoding="utf-8"); self.assertIn(f"<strong>{tr(yil_bordro(50000, True)[0])} TL</strong>", h)
    def test_kredi_sayfalari(self):
        L = sayfalar("kredi-hesaplama", r"(\d+)-tl-(ihtiyac|konut|tasit)-kredisi-taksiti"); self.assertEqual(len(L), 20)
        for ad, P, tur in L:
            t = tablolar("kredi-hesaplama/" + ad)[0]; f = [sayi(x) for x in t[0][1:]]
            for r in t[1:]:
                n = int(sayi(r[0]))
                if tur == "ihtiyac": self.assertLessEqual(n, 36 if int(P) <= 250000 else 24, ad)
                for o, h in zip(f, r[1:]):
                    with self.subTest(sayfa=ad, vade=n, faiz=o):
                        i = o / 100 * (1 if tur == "konut" else D("1.30")); self.assertEqual(sayi(h), K(D(P) * i * (1 + i) ** n / ((1 + i) ** n - 1)))
    def test_mevduat_sayfalari(self):
        for ad, P in sayfalar("mevduat-faizi-hesaplama", r"(\d+)-tl-mevduat-faizi-ne-kadar"):
            t = tablolar("mevduat-faizi-hesaplama/" + ad)[0]; f = [sayi(x) for x in t[0][1:]]
            for r in t[1:]:
                n = int(sayi(r[0])); s = D(".175") if n <= 180 else D(".15") if n <= 365 else D(".10")
                for o, h in zip(f, r[1:]):
                    with self.subTest(sayfa=ad, gun=n, faiz=o): self.assertEqual(sayi(h), K(D(P) * o / 100 * n / 365 * (1 - s)))
    def test_kidem_sayfalari(self):
        for ad, n in sayfalar("kidem-tazminati-hesaplama", r"(\d+)-yil-calisan-ne-kadar-kidem-tazminati-alir"):
            for r in tablolar("kidem-tazminati-hesaplama/" + ad)[0][1:]:
                u = sayi(r[0]); b = min(u, D("73729.87")) * int(n); g = 28 if int(n) == 1 else 42 if int(n) <= 3 else 56
                with self.subTest(sayfa=ad, ucret=u): self.assertEqual([sayi(x) for x in r[1:4]], [K(b), K(b) - K(b * D(".00759")), K(u / 30 * g)])
    def test_kira_sayfalari(self):
        O = {"aralik-2026": "31.13", "kasim-2026": "31.23", "ekim-2026": "31.49", "eylul-2026": "31.79", "agustos-2026": "31.90", "temmuz-2026": "32.03", "haziran-2026": "32.24", "mayis-2026": "32.43", "nisan-2026": "32.82", "mart-2026": "33.39", "subat-2026": "33.98", "ocak-2026": "34.88"}
        for ay, o in O.items():
            for r in tablolar(f"kira-artis-hesaplama/{ay}-kira-artis-orani")[0][1:]:
                k = sayi(r[0]); a = K(k * D(o) / 100)
                with self.subTest(ay=ay, kira=k): self.assertEqual([sayi(x) for x in r[1:4]], [a, k + a, a * 12])
    def test_emeklilik_yil_sayfalari(self):
        E = [dt.date.fromisoformat(x) for x in RastgeleEmeklilik.E]; Kd = [dt.date.fromisoformat(x) for x in RastgeleEmeklilik.Kd]
        aralik = lambda S, y: (5000 + 75 * sum(dt.date(y, 1, 1) > s for s in S), 5000 + 75 * sum((dt.date(y, 12, 31) if y < 1999 else dt.date(1999, 9, 8)) > s for s in S))
        yaz = lambda a: "–".join(dict.fromkeys(f"{x:,}".replace(",", ".") for x in a))
        satir = {int(r[0]): r for r in tablolar("ne-zaman-emekli-olurum/giris-yilina-gore")[0][1:] if r[0].isdigit()}
        for y in range(1976, 2000):
            with self.subTest(yil=y): self.assertIn(f"K {yaz(aralik(Kd, y))} / E {yaz(aralik(E, y))} gün", satir[y][2])
    def test_zam_sayfalari(self):
        for yol, memur in (("ocak-2027-emekli-zammi", 0), ("ocak-2027-memur-zammi", 1)):
            t = tablolar(yol)[0]
            for r in t[1:]:
                z = bilesik(*T.TUFE, sayi(r[0])); s = z / D("1.07") * D("1.05") if memur else z; taban = 60000 if memur else 30000
                with self.subTest(sayfa=yol, aralik=r[0]): self.assertEqual(sayi(r[3 if memur else 1]), K((s - 1) * 100)); self.assertEqual(sayi(r[4 if memur else 2]), K(taban * s))
    def test_kidem_tavani_sayfasi(self):
        for r in tablolar("2027-kidem-tazminati-tavani")[0][1:]:
            z = bilesik(*T.TUFE, sayi(r[0])) / D("1.07") * D("1.05")
            with self.subTest(aralik=r[0]): self.assertEqual(sayi(r[2]), K(D("73729.87") * z))


# ================================================================== E) Metin: sayılara gelen ekler ve ondalık yazımı
from ekler import sonek
TUR = [(r"([dt][ae])n?", "de"), (r"([dt][ıiuü]r)", "dir"), (r"(y?[ıiuü])", "i"), (r"(y?[ae])", "e"), (r"(n?[ıiuü]n)", "in")]
def ek_yanlis(m):
    y = set()
    for d, t in TUR:
        for x in re.finditer(r"(?<![\w.,])(%?\d+(?:\.\d{3})*(?:,\d+)?)['’]" + d + r"(?![\w’'])", m):
            if x.group(2) != sonek(x.group(1), t): y.add(x.group())
    return y

class Ekler(unittest.TestCase):
    def test_elle_yazilmis_ornekler(self):       # tablo kendisini doğrulamasın diye okunuşa göre elle
        for s, t, b in [("2026", "de", "da"), ("2027", "de", "de"), ("2030", "de", "da"), ("2019", "de", "da"), ("2023", "de", "te"), ("2040", "de", "ta"), ("2000", "de", "de"), ("60", "dir", "tır"), ("58", "dir", "dir"), ("63", "dir", "tür"), ("65", "dir", "tir"),
                        ("%31,13", "i", "ü"), ("%31,90", "i", "ı"), ("%32,24", "i", "ü"), ("190.000", "i", "i"), ("5", "i", "i"), ("1.000.000", "de", "da"), ("%7", "in", "nin"), ("400", "e", "e"), ("2026", "in", "nın"), ("%5", "in", "in")]:
            with self.subTest(sayi=s, ek=t): self.assertEqual(sonek(s, t), b)

class Metin(unittest.TestCase):
    def metinler(self):
        for f in sorted(SITE.rglob("index.html")):
            s = f.read_text(encoding="utf-8"); s = re.sub(r"<style.*?</style>|<script(?! type=\"application/ld).*?</script>", " ", s, flags=re.S); yield f.parent.relative_to(SITE).as_posix(), html.unescape(re.sub(r"<[^>]+>", "", s) + " " + " ".join(re.findall(r'content="([^"]*)"', s)))
    def test_sayi_ekleri(self):
        for ad, m in self.metinler():
            with self.subTest(sayfa=ad): self.assertEqual(ek_yanlis(m), set())
    def test_mevduat_stopajinda_bitis_tarihi_yok(self):   # 11444 s. Karar yalnız tahvil/bono/kira sertifikası
        m = dict(self.metinler())["mevduat-faizi-hesaplama"]; self.assertNotIn("Kararla 31 Aralık 2026'ya kadar uzatıldı", m); self.assertIn("mevduat için değil", m)
    def test_borclanma_oranlari(self):           # 5510 m.41, 7566 s.K.: doğum %32, askerlik ve diğerleri %45; günlük asgari ücretten
        m = dict(self.metinler())["rehber/ne-zaman-emekli-olurum-eyt-sartlari"]
        for t in ("352,32", "495,45", "458,30", "644,49"):
            with self.subTest(tutar=t): self.assertIn(t, m)
    def test_duzeltilen_yanlislar_geri_gelmesin(self):
        yanlis = ["Deneme süresi, ücretsiz izin", "2024'ten itibaren SGDP", "SGK yazısıyla ayrılanlar ise ödenek alabilir", "askerlik, evlilik gibi hallerde hak doğabilir", "ayın ilk haftasında, Bağ-Kur", "%30 daha ucuz", "50–56"]
        for ad, m in self.metinler():
            with self.subTest(sayfa=ad): self.assertEqual([y for y in yanlis if y in m], [])
    def test_guncelleme_tarihleri_tutarli(self):
        for ad, m in self.metinler():
            u, a = re.findall(r"Güncel oranlar: ([\d.]+\d)", m), re.findall(r"Son güncelleme: (\d\d\.\d\d\.\d{4})", m)
            if u and a:
                with self.subTest(sayfa=ad): self.assertEqual(set(u), set(a))
    def test_ondalik_nokta_yok(self):
        for ad, m in self.metinler():
            with self.subTest(sayfa=ad): self.assertEqual({x for x in re.findall(r"(?<![\w.,/:-])[01]\.\d{4}(?![\d.])", m)}, set())


for _s in (T.Maas, T.Kidem, T.Emeklilik, T.Izin):   # üst sınıfların kendi testleri burada yinelenmesin
    for _a in [a for a in dir(_s) if a.startswith("test_")]:
        for _c in (RastgeleMaas, RastgeleKidem, RastgeleEmeklilik, RastgeleIzin):
            if issubclass(_c, _s): setattr(_c, _a, None)

if __name__ == "__main__":
    unittest.main()
