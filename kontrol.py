"""Yayın öncesi hızlı kontrol: kırık iç bağlantı, JS hatası, 2027 asgari ücret tutarı.
Kullanım: python3 kontrol.py   (site/ derlenmiş olmalı)"""
import pathlib, re, subprocess, sys, time
import donem, sayfalar

site = pathlib.Path("site"); hata = []
for f in site.rglob("*.html"):
    for h in re.findall(r'href="(/[^"#?]*)', f.read_text(encoding="utf-8")):
        t = site / h.lstrip("/")
        if not (t.is_file() or (t / "index.html").is_file()): hata.append(f"kırık bağlantı: {f} → {h}")
a = donem.asg27()
if a:
    s = (site / "2027-asgari-ucret/index.html").read_text(encoding="utf-8")
    if f"net {sayfalar.fmt(a['net'])} TL" not in s: hata.append("2027 sayfasında net tutar yok")

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "-d", "site"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
        pg.on("pageerror", lambda e: hata.append(f"JS hatası {pg.url}: {e}"))
        for u in ["", "maas-hesaplama/", "ocak-2027-zam-hesaplama/?grup=asgari", "issizlik-maasi-hesaplama/",
                  "emekli-maasi-hesaplama/", "2027-asgari-ucret/", "kidem-tazminati-hesaplama/"]:
            pg.goto(f"http://localhost:8765/{u}"); pg.wait_for_timeout(400)
            v = pg.evaluate("() => { const h = document.querySelector('#result .hero .v, #sonuc .hero .v, #tiles .tile.main .v'); return h ? h.textContent : '' }")
            if u and "2027-asgari" not in u and not v: hata.append(f"sonuç boş: {u}")
            if a and u.startswith("ocak-2027-zam") and v.strip() != f"{sayfalar.fmt(a['net'])} TL": hata.append(f"zam aracı tutarı farklı: {v}")
        b.close()
finally:
    srv.terminate()
print("\n".join(hata) if hata else "Kontrol tamam: bağlantılar, JS ve tutarlar sorunsuz.")
sys.exit(1 if hata else 0)
