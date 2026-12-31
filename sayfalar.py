"""Yıl ve tutar bazlı otomatik sayfalar. build.py tarafından çağrılır; page() ve ARACLAR oradan gelir."""
from ekler import sonek
import json, subprocess, datetime, pathlib
import donem as donem_

def fmt(n): return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
def fmt0(n): return f"{int(round(n)):,}".replace(",", ".")

# ---------------- Maaş: brüt → net ve net → brüt sayfaları ----------------
BRUT_LISTE = [33030, 35000, 40000, 45000, 50000, 55000, 60000, 65000, 70000, 75000, 80000, 90000, 100000, 110000, 120000, 130000, 150000, 175000, 200000, 250000, 300000]
NET_LISTE = [30000, 35000, 40000, 45000, 50000, 55000, 60000, 70000, 80000, 90000, 100000, 120000, 150000, 200000]

def maas_hesapla(tutarlar_brut, tutarlar_net, yil=2026):
    """Aracın JS motorunu Node ile çalıştırır; her tutar için 12 aylık satırları döndürür."""
    html = pathlib.Path("maas-net-brut.html").read_text(encoding="utf-8")
    js = html.split("<script>")[1].split("// Sabit örnek")[0]
    js = js.replace("const ", "var ").replace("let ", "var ")
    don = "var DONEM=" + json.dumps({"asg27": donem_.ASG_2027_BRUT, "vergi27": donem_.VERGI_2027, "gecis": 0}) + ";var location={search:''};"
    kukla = """var document={getElementById:()=>({classList:{toggle(){}},insertAdjacentHTML(){},textContent:"",checked:false,value:""}),querySelector:()=>({innerHTML:""})};"""
    runner = don + kukla + js + """
var P=PARAMS[%d]; var out={brut:{},net:{}};
for (var b of %s){ dir='brut'; out.brut[b]=yilHesap(b,P,5,false); }
for (var n of %s){ dir='net'; out.net[n]=yilHesap(n,P,5,false); }
console.log(JSON.stringify(out));
""" % (yil, json.dumps(tutarlar_brut), json.dumps(tutarlar_net))
    r = subprocess.run(["node", "-e", runner], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"]

def maas_tablo(rows):
    tr = "".join(f"<tr><td>{AYLAR[i]}</td><td class=n>{fmt(r['brut'])}</td><td class=n>{fmt(r['sgk']+r['iss'])}</td><td class=n>{fmt(r['gv'])}</td><td class=n>{fmt(r['damga'])}</td><td class=n><strong>{fmt(r['net'])}</strong></td></tr>" for i, r in enumerate(rows))
    t = lambda k: fmt(sum(r[k] for r in rows))
    return f"""<div class="scroll"><table><thead><tr><th>Ay</th><th class=n>Brüt</th><th class=n>SGK + işsizlik</th><th class=n>Gelir vergisi</th><th class=n>Damga</th><th class=n>Net</th></tr></thead><tbody>{tr}</tbody><tfoot><tr><td><strong>Yıllık</strong></td><td class=n>{t('brut')}</td><td class=n>{fmt(sum(r['sgk']+r['iss'] for r in rows))}</td><td class=n>{t('gv')}</td><td class=n>{t('damga')}</td><td class=n><strong>{t('net')}</strong></td></tr></tfoot></table></div>"""

def maas_sayfalari(page, SITE):
    A = donem_.asg27(); b27 = [b for b in BRUT_LISTE if b >= A["brut"]]; n27 = [n for n in NET_LISTE if n >= A["net"]]
    eski = maas_hesapla(BRUT_LISTE, NET_LISTE, 2026); yeni = maas_hesapla(b27, n27, 2027)
    data = {k: {**eski[k], **yeni[k]} for k in ("brut", "net")}
    ort = lambda rows: fmt(sum(r["net"] for r in rows) / 12)
    DILIM = {2027: "240.000 TL'yi aşınca %20, 500.000 TL'yi aşınca %27", 2026: "190.000 TL'yi aşınca %20, 400.000 TL'yi aşınca %27"}
    ESKI_NOT = f'<div class="note">Bu sayfa 2026 hesabını gösterir. 1 Ocak 2027\'den itibaren asgari ücret brüt {fmt(A["brut"])} TL, net {fmt(A["net"])} TL olduğu için tam zamanlı bir işte ücret bunun altında olamaz. <a href="/2027-asgari-ucret/">2027 asgari ücret</a></div>'
    urls = []
    # hub
    satir = lambda b: f"<tr><td><a href='/maas-hesaplama/{b}-tl-brut-maas-net-ne-kadar/'>{fmt0(b)} TL brüt</a></td><td class=n>{fmt(data['brut'][str(b)][0]['net'])}</td><td class=n>{fmt(data['brut'][str(b)][11]['net'])}</td><td class=n>{ort(data['brut'][str(b)])}</td><td class=n>{ort(eski['brut'][str(b)])}</td></tr>"
    satir_n = lambda n: f"<tr><td><a href='/maas-hesaplama/net-{n}-tl-maas-brut-ne-kadar/'>{fmt0(n)} TL net</a></td><td class=n>{fmt(data['net'][str(n)][0]['brut'])}</td><td class=n>{fmt(data['net'][str(n)][11]['brut'])}</td><td class=n>{fmt(data['net'][str(n)][0]['maliyet'])}</td></tr>"
    page("maas-hesaplama/brut-net-maas-tablosu", "2027 Brüt–Net Maaş Tablosu: Hangi Brüt Ne Kadar Net Eder?",
         f"2027 brüt maaş karşılığı net maaş tablosu: {fmt0(b27[0])} TL'den 300.000 TL'ye kadar Ocak ve Aralık net tutarları, netten brüte karşılıklar. Her satır ayrıntılı 12 aylık hesaba gider.",
         f"""<h1>2027 Brüt–Net Maaş Tablosu</h1><p class="sub">Ocak ayında vergi dilimi sıfırdan başladığı için net yüksek, Aralık'ta düşüktür. Ayrıntılı 12 aylık hesap için tutara tıklayın; kendi tutarınız için <a href="/maas-hesaplama/">maaş hesaplama aracını</a> kullanın.</p>
<section class="card"><h2>Brütten nete</h2><div class="scroll"><table><thead><tr><th>Brüt</th><th class=n>Ocak neti</th><th class=n>Aralık neti</th><th class=n>Aylık ortalama net</th><th class=n>2026 ortalaması</th></tr></thead><tbody>{''.join(satir(b) for b in b27)}</tbody></table></div><p class="small">2027 asgari ücreti: brüt {fmt(A['brut'])} TL, net {fmt(A['net'])} TL. 2026 hesabıyla kalan tutarlar: {' · '.join(f"<a href='/maas-hesaplama/{x}-tl-brut-maas-net-ne-kadar/'>{fmt0(x)} TL brüt</a>" for x in BRUT_LISTE if x not in b27)} · {' · '.join(f"<a href='/maas-hesaplama/net-{x}-tl-maas-brut-ne-kadar/'>{fmt0(x)} TL net</a>" for x in NET_LISTE if x not in n27)}</p></section>
<section class="card"><h2>Netten brüte</h2><p class="small">Net maaş sabit kalacak şekilde her ay gereken brüt; Ocak'ta en düşük, Aralık'ta en yüksek.</p><div class="scroll"><table><thead><tr><th>Net</th><th class=n>Ocak brütü</th><th class=n>Aralık brütü</th><th class=n>Ocak işveren maliyeti</th></tr></thead><tbody>{''.join(satir_n(n) for n in n27)}</tbody></table></div></section>""", "maas-hesaplama")
    urls.append(f"{SITE}/maas-hesaplama/brut-net-maas-tablosu/")
    for b in BRUT_LISTE:
        rows = data["brut"][str(b)]; o = rows[0]; yil = 2027 if b in b27 else 2026; e = eski["brut"][str(b)]
        ek_ = f" 2026 Ocak'ta aynı brütün neti {fmt(e[0]['net'])} TL idi." if yil == 2027 else ""
        slug = f"maas-hesaplama/{b}-tl-brut-maas-net-ne-kadar"
        title = f"{fmt0(b)} TL Brüt Maaş Net Ne Kadar? ({yil})"
        page(slug, title, f"{yil}'{sonek(yil, 'de')} {fmt0(b)} TL brüt maaşın neti Ocak'ta {fmt(o['net'])} TL, yıl ortalaması {fmt(sum(r['net'] for r in rows)/12)} TL. SGK, gelir vergisi ve damga kesintileri ay ay.",
             f"""<h1>{fmt0(b)} TL brüt maaş net ne kadar?</h1>
<p class="sub">{yil}'{sonek(yil, 'de')} {fmt0(b)} TL brüt maaşın Ocak ayı neti <strong>{fmt(o['net'])} TL</strong>, Aralık neti <strong>{fmt(rows[11]['net'])} TL</strong>; yıllık toplam net <strong>{fmt(sum(r['net'] for r in rows))} TL</strong>. İşverene aylık maliyet {fmt(o['maliyet'])} TL (imalat teşvikiyle).{ek_}</p>{ESKI_NOT if yil == 2026 else ''}
<section class="card"><h2>Ocak ayı kesintileri</h2><div class="scroll"><table><tbody>
<tr><td>Brüt ücret</td><td class=n>{fmt(o['brut'])} TL</td></tr>
<tr><td>SGK işçi primi (%14)</td><td class=n>−{fmt(o['sgk'])} TL</td></tr>
<tr><td>İşsizlik sigortası (%1)</td><td class=n>−{fmt(o['iss'])} TL</td></tr>
<tr><td>Gelir vergisi (asgari ücret istisnası düşülmüş)</td><td class=n>−{fmt(o['gv'])} TL</td></tr>
<tr><td>Damga vergisi</td><td class=n>−{fmt(o['damga'])} TL</td></tr>
<tr><td><strong>Net ücret</strong></td><td class=n><strong>{fmt(o['net'])} TL</strong></td></tr></tbody></table></div>
<p><a class="btn" style="display:inline-block;margin-top:10px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="/maas-hesaplama/?brut={b}&yil={yil}">Bu tutarla aracı aç: BES, teşvik ve yıl seçeneklerini değiştir</a></p></section>
<section class="card"><h2>12 aylık tablo</h2><p class="small">Kümülatif matrah {DILIM[yil]} dilimi devreye girer; net bu yüzden yıl içinde düşer.</p>{maas_tablo(rows)}</section>
<section class="card"><h2>Yakın tutarlar</h2><p>{' · '.join(f"<a href='/maas-hesaplama/{x}-tl-brut-maas-net-ne-kadar/'>{fmt0(x)} TL</a>" for x in BRUT_LISTE if x != b)}</p><p><a href="/maas-hesaplama/brut-net-maas-tablosu/">Tüm tablo</a> · <a href="/maas-hesaplama/">Maaş hesaplama aracı</a></p></section>""", "maas-hesaplama")
        urls.append(f"{SITE}/{slug}/")
    for n in NET_LISTE:
        rows = data["net"][str(n)]; o = rows[0]; yil = 2027 if n in n27 else 2026; e = eski["net"][str(n)]
        ek_ = f" 2026 Ocak'ta aynı net için {fmt(e[0]['brut'])} TL brüt gerekiyordu." if yil == 2027 else ""
        slug = f"maas-hesaplama/net-{n}-tl-maas-brut-ne-kadar"
        title = f"Net {fmt0(n)} TL Maaşın Brütü Ne Kadar? ({yil})"
        page(slug, title, f"{yil}'{sonek(yil, 'de')} net {fmt0(n)} TL maaş için Ocak'ta {fmt(o['brut'])} TL, Aralık'ta {fmt(rows[11]['brut'])} TL brüt gerekir. İşveren maliyeti ve 12 aylık brüt tablosu.",
             f"""<h1>Net {fmt0(n)} TL maaşın brütü ne kadar?</h1>
<p class="sub">Net maaş her ay {fmt0(n)} TL kalacaksa Ocak'ta <strong>{fmt(o['brut'])} TL</strong>, Aralık'ta <strong>{fmt(rows[11]['brut'])} TL</strong> brüt gerekir; yıllık brüt toplam <strong>{fmt(sum(r['brut'] for r in rows))} TL</strong>. İşverene Ocak maliyeti {fmt(o['maliyet'])} TL.{ek_}</p>{ESKI_NOT if yil == 2026 else ''}
<section class="card"><h2>Neden brüt yıl içinde artar?</h2><p>Gelir vergisi yıllık birikimli matraha göre hesaplanır; dilim yükseldikçe aynı neti sağlamak için daha yüksek brüt gerekir. Net anlaşmalı sözleşmelerde işveren bu farkı üstlenir.</p>
<p><a style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="/maas-hesaplama/?net={n}&yil={yil}">Bu tutarla aracı aç</a></p></section>
<section class="card"><h2>12 aylık brüt tablosu</h2>{maas_tablo(rows)}</section>
<section class="card"><h2>Yakın tutarlar</h2><p>{' · '.join(f"<a href='/maas-hesaplama/net-{x}-tl-maas-brut-ne-kadar/'>net {fmt0(x)} TL</a>" for x in NET_LISTE if x != n)}</p><p><a href="/maas-hesaplama/brut-net-maas-tablosu/">Tüm tablo</a> · <a href="/maas-hesaplama/">Maaş hesaplama aracı</a></p></section>""", "maas-hesaplama")
        urls.append(f"{SITE}/{slug}/")
    return urls

# ---------------- Emeklilik: giriş yılına göre sayfalar ----------------
EYT_E = [("1980-11-23",5000),("1982-05-23",5075),("1983-11-23",5150),("1985-05-23",5225),("1986-11-23",5300),("1988-05-23",5375),("1989-11-23",5450),("1991-05-23",5525),("1992-11-23",5600),("1994-05-23",5675),("1995-11-23",5750),("1997-05-23",5825),("1998-11-23",5900),("1999-09-08",5975)]
EYT_K = [("1985-05-23",5000),("1986-05-23",5075),("1987-05-23",5150),("1988-05-23",5225),("1989-05-23",5300),("1990-05-23",5375),("1991-05-23",5450),("1992-05-23",5525),("1993-05-23",5600),("1994-05-23",5675),("1995-05-23",5750),("1996-05-23",5825),("1997-05-23",5900),("1999-09-08",5975)]
Y2008 = {"K":[(2035,58),(2037,59),(2039,60),(2041,61),(2043,62),(2045,63),(2047,64),(9999,65)], "E":[(2035,60),(2037,61),(2039,62),(2041,63),(2043,64),(9999,65)]}

def eyt_gun(tablo, tarih):
    for ust, gun in tablo:
        if tarih <= ust: return gun
    return 5975

def emeklilik_sayfalari(page, SITE):
    urls = []
    yillar = list(range(1976, 2027))
    bugun = datetime.date.today()
    hub_rows = []
    for y in yillar:
        slug = f"ne-zaman-emekli-olurum/{y}-girisli-ne-zaman-emekli-olur"
        if y <= 1999:
            donem = "8 Eylül 1999 ve öncesi (EYT)"
            # yıl içinde giriş tarihine göre gün değişebilir: yıl başı ve yıl sonu (veya 8 Eylül) değerleri
            bas, son = f"{y}-01-01", (f"{y}-09-08" if y == 1999 else f"{y}-12-31")
            gE = sorted({eyt_gun(EYT_E, bas), eyt_gun(EYT_E, son)}); gK = sorted({eyt_gun(EYT_K, bas), eyt_gun(EYT_K, son)})
            gEs = "–".join(f"{g:,}".replace(",",".") for g in gE); gKs = "–".join(f"{g:,}".replace(",",".") for g in gK)
            ozet = f"Yaş şartı yok. Erkek: 25 yıl sigortalılık + {gEs} gün; kadın: 20 yıl sigortalılık + {gKs} gün."
            sart = f"""<div class="scroll"><table><thead><tr><th></th><th>Kadın</th><th>Erkek</th></tr></thead><tbody>
<tr><td>Yaş şartı</td><td>Yok (EYT)</td><td>Yok (EYT)</td></tr>
<tr><td>Sigortalılık süresi</td><td>20 yıl → {y+20}'{sonek(y+20,'de')} dolar</td><td>25 yıl → {y+25}'{sonek(y+25,'de')} dolar</td></tr>
<tr><td>Prim günü</td><td>{gKs} gün{' (giriş tarihine göre)' if len(gK)>1 else ''}</td><td>{gEs} gün{' (giriş tarihine göre)' if len(gE)>1 else ''}</td></tr>
<tr><td>Prim yetmiyorsa: yaştan emeklilik</td><td>15 yıl + 3.600 gün + 58 yaş</td><td>15 yıl + 3.600 gün + 60 yaş</td></tr></tbody></table></div>
<p class="small">Yaştan emeklilikte 23 Mayıs 1961 ve öncesinde doğan kadınlarla 23 Mayıs 1959 ve öncesinde doğan erkeklerde yaş daha düşük olabilir (506 sayılı Kanun geçici 81/C).</p>
<p>Sigortalılık süresi takvimle işler: {y} girişli bir kadının 20 yılı {y+20}'{sonek(y+20,'de')}, bir erkeğin 25 yılı {y+25}'{sonek(y+25,'de')} dolmuştur. Bu süre dolduğu ve prim günü tamamlandığı anda, yaşa bakılmaksızın emeklilik başvurusu yapılabilir. Prim günü eksikse çalışarak ya da askerlik/doğum borçlanmasıyla tamamlanır.</p>
<div class="note">Giriş tarihi yılın hangi gününde olduğuna göre prim günü basamağı değişebilir; kesin basamak için aracı tam tarihle kullanın. 18 yaşından önce girişlerde sigortalılık süresi 18 yaştan başlatılır.</div>"""
            ornek = f"""<h3>Prim gününe göre durum</h3><div class="scroll"><table><thead><tr><th>Mevcut prim günü</th><th>Erkek ({gE[-1]:,} gün)</th><th>Kadın ({gK[-1]:,} gün)</th></tr></thead><tbody>""".replace(",",".") + "".join(
                f"<tr><td>{g:,} gün</td><td>{'Tamam' if g>=gE[-1] else f'{gE[-1]-g:,} gün eksik (≈{(gE[-1]-g)/30:.0f} ay)'}</td><td>{'Tamam' if g>=gK[-1] else f'{gK[-1]-g:,} gün eksik (≈{(gK[-1]-g)/30:.0f} ay)'}</td></tr>".replace(",",".") for g in [4500,5000,5500,6000]) + "</tbody></table></div>"
            hub_rows.append((y, "EYT", f"Yaş yok · K {gKs} / E {gEs} gün"))
        elif y <= 2008:
            donem = "9 Eylül 1999 – 30 Nisan 2008" if y < 2008 else "2008 (30 Nisan'a kadar 1999–2008 kuralları, 1 Mayıs'tan sonra 2008 sonrası kuralları)"
            ozet = "Kadın 58, erkek 60 yaş + 7.000 gün; ya da aynı yaş + 25 yıl sigortalılık + 4.500 gün."
            sart = f"""<div class="scroll"><table><thead><tr><th>Seçenek</th><th>Kadın</th><th>Erkek</th></tr></thead><tbody>
<tr><td>Normal emeklilik</td><td>58 yaş + 7.000 gün</td><td>60 yaş + 7.000 gün</td></tr>
<tr><td>Yaştan (kısmi) emeklilik</td><td>58 yaş + 25 yıl ({y+25}) + 4.500 gün</td><td>60 yaş + 25 yıl ({y+25}) + 4.500 gün</td></tr></tbody></table></div>
<p>Bu grupta belirleyici şart yaştır: 7.000 günü ne kadar erken doldurursanız doldurun, kadınlar 58, erkekler 60 yaşını beklemek zorundadır. "Kademeli emeklilik" adıyla tartışılan ve bu yaşı düşürmesi beklenen düzenleme henüz yasalaşmadı.</p>"""
            ornek = "<h3>Doğum yılına göre emeklilik yılı (prim şartı tamamlanmışsa)</h3><div class=\"scroll\"><table><thead><tr><th>Doğum yılı</th><th>Kadın (58 yaş)</th><th>Erkek (60 yaş)</th></tr></thead><tbody>" + "".join(f"<tr><td>{d}</td><td>{d+58}</td><td>{d+60}</td></tr>" for d in range(1965, 1996, 5)) + "</tbody></table></div>"
            hub_rows.append((y, "1999–2008", "K 58 / E 60 yaş + 7.000 gün (veya 25 yıl + 4.500)"))
        else:
            donem = "1 Mayıs 2008 ve sonrası (5510 sayılı Kanun)"
            # 7200 günü kesintisiz çalışarak tamamlama yılı
            tam = y + 20
            yasK = next(a for u, a in Y2008["K"] if tam <= u); yasE = next(a for u, a in Y2008["E"] if tam <= u)
            ozet = f"7.200 gün + kademeli yaş. Kesintisiz çalışmayla 7.200 gün {tam}'{sonek(tam,'de')} dolar; o yıl için yaş şartı kadın {yasK}, erkek {yasE}."
            sart = f"""<div class="scroll"><table><thead><tr><th>Seçenek</th><th>Prim günü</th><th>Yaş (7.200 günün tamamlandığı yıla göre)</th></tr></thead><tbody>
<tr><td>Normal emeklilik</td><td>7.200 gün</td><td>Aşağıdaki basamak tablosuna göre K 58–65 / E 60–65</td></tr>
<tr><td>Yaştan (kısmi) emeklilik</td><td>5.400 gün</td><td>2035'e kadar K 61 / E 63; sonra iki yılda bir +1, en çok 65</td></tr></tbody></table></div>
<h3>7.200 günün tamamlandığı yıla göre yaş</h3><div class="scroll"><table><thead><tr><th>Tamamlama yılı</th><th class=n>Kadın</th><th class=n>Erkek</th></tr></thead><tbody>
<tr><td>2035'e kadar</td><td class=n>58</td><td class=n>60</td></tr><tr><td>2036–2037</td><td class=n>59</td><td class=n>61</td></tr><tr><td>2038–2039</td><td class=n>60</td><td class=n>62</td></tr><tr><td>2040–2041</td><td class=n>61</td><td class=n>63</td></tr><tr><td>2042–2043</td><td class=n>62</td><td class=n>64</td></tr><tr><td>2044–2045</td><td class=n>63</td><td class=n>65</td></tr><tr><td>2046–2047</td><td class=n>64</td><td class=n>65</td></tr><tr><td>2048 ve sonrası</td><td class=n>65</td><td class=n>65</td></tr></tbody></table></div>
<p>{y} yılında sigortalı olup hiç boşluk vermeden çalışan biri 7.200 günü <strong>{tam}</strong> yılında tamamlar; o yıl için yaş şartı kadınlarda <strong>{yasK}</strong>, erkeklerde <strong>{yasE}</strong>'{sonek(yasE,'dir')}. Çalışmada boşluk varsa tamamlama yılı ileri kayar ve yaş şartı bir basamak yükselebilir.</p>"""
            ornek = f"<h3>Doğum yılına göre en erken emeklilik (kesintisiz çalışma varsayımıyla)</h3><div class=\"scroll\"><table><thead><tr><th>Doğum yılı</th><th>Kadın</th><th>Erkek</th></tr></thead><tbody>" + "".join(
                f"<tr><td>{d}</td><td>{max(tam, d+yasK)} ({max(yasK, tam-d)} yaş)</td><td>{max(tam, d+yasE)} ({max(yasE, tam-d)} yaş)</td></tr>" for d in range(max(1970, y-40), min(y-14, 2012)+1, 5)) + "</tbody></table></div>"
            hub_rows.append((y, "2008 sonrası", f"7.200 gün ({tam}) · K {yasK} / E {yasE} yaş"))
        title = f"{y} Girişli Ne Zaman Emekli Olur? Kadın ve Erkek Emeklilik Şartları"
        page(slug, title, f"İlk sigorta girişi {y} olanlar için emeklilik şartları: {ozet} Yaş, prim günü ve sigortalılık süresi; kadın ve erkek için ayrı ayrı.",
             f"""<h1>{y} girişli ne zaman emekli olur?</h1>
<p class="sub">İlk sigorta girişi {y} olan SSK (4/a) çalışanları <strong>{donem}</strong> dönemi kurallarına tabidir. {ozet}</p>
<section class="card"><h2>Emeklilik şartları</h2>{sart}
<p><a style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="/ne-zaman-emekli-olurum/?giris=01.07.{y}">Doğum tarihim ve prim günümle kesin tarihi hesapla</a></p></section>
<section class="card">{ornek}</section>
<section class="card"><h2>Diğer giriş yılları</h2><p>{' · '.join(f"<a href='/ne-zaman-emekli-olurum/{x}-girisli-ne-zaman-emekli-olur/'>{x}</a>" for x in range(max(1976,y-5), min(2026,y+5)+1) if x != y)}</p><p><a href="/ne-zaman-emekli-olurum/giris-yilina-gore/">Tüm yıllar</a> · <a href="/ne-zaman-emekli-olurum/">Ne zaman emekli olurum aracı</a> · <a href="/emekli-maasi-hesaplama/">Emekli maaşım ne kadar olur?</a></p></section>""", "ne-zaman-emekli-olurum")
        urls.append(f"{SITE}/{slug}/")
    page("ne-zaman-emekli-olurum/giris-yilina-gore", "Sigorta Giriş Yılına Göre Emeklilik Şartları (1976–2026)",
         "İlk sigorta giriş yılınıza göre emeklilik yaşı, prim günü ve sigortalılık süresi: EYT, 1999–2008 ve 2008 sonrası dönemlerin tamamı tek tabloda.",
         f"""<h1>Giriş yılına göre emeklilik şartları</h1><p class="sub">İlk sigorta giriş yılınızı bulun; ayrıntı ve örnekler için yıla tıklayın.</p>
<section class="card"><div class="scroll"><table><thead><tr><th>Giriş yılı</th><th>Dönem</th><th>Şartlar (özet)</th></tr></thead><tbody>{''.join(f"<tr><td><a href='/ne-zaman-emekli-olurum/{y}-girisli-ne-zaman-emekli-olur/'>{y}</a></td><td>{d}</td><td>{s}</td></tr>" for y,d,s in hub_rows)}</tbody></table></div></section>""", "ne-zaman-emekli-olurum")
    urls.append(f"{SITE}/ne-zaman-emekli-olurum/giris-yilina-gore/")
    return urls

# ---------------- Kira: ay bazlı sayfalar ----------------
# [yenileme ayı, slug, TÜFE 12 ay ort., yıllık TÜFE, Yİ-ÜFE 12 ay ort., veri ayı]
KIRA = [
 ("Ocak 2027","ocak-2027",None,None,None,"Aralık 2026 (4 Ocak 2027'de açıklanacak)"),
 ("Aralık 2026","aralik-2026",31.13,30.08,27.89,"Kasım 2026"),("Kasım 2026","kasim-2026",31.23,29.77,27.83,"Ekim 2026"),
 ("Ekim 2026","ekim-2026",31.49,29.73,27.81,"Eylül 2026"),("Eylül 2026","eylul-2026",31.79,31.51,27.76,"Ağustos 2026"),
 ("Ağustos 2026","agustos-2026",31.90,31.75,27.54,"Temmuz 2026"),("Temmuz 2026","temmuz-2026",32.03,32.11,27.26,"Haziran 2026"),
 ("Haziran 2026","haziran-2026",32.24,32.61,26.96,"Mayıs 2026"),("Mayıs 2026","mayis-2026",32.43,32.37,26.48,"Nisan 2026"),
 ("Nisan 2026","nisan-2026",32.82,30.87,25.98,"Mart 2026"),("Mart 2026","mart-2026",33.39,31.53,25.60,"Şubat 2026"),
 ("Şubat 2026","subat-2026",33.98,30.65,25.39,"Ocak 2026"),("Ocak 2026","ocak-2026",34.88,None,25.36,"Aralık 2025"),
]
def pct(x): return "%" + f"{x:.2f}".replace(".", ",")

def kira_sayfalari(page, SITE):
    import tefe_tufe
    urls = []
    kiralar = [10000, 15000, 20000, 25000, 30000, 40000, 50000, 75000]
    for ay, slug, t12, ty, u12, veri in KIRA:
        full = f"kira-artis-hesaplama/{slug}-kira-artis-orani"
        link = f"/kira-artis-hesaplama/?ay={ay.replace(' ', '%20')}"
        if t12 is None:
            body = f"""<h1>{ay} kira artış oranı ne kadar?</h1>
<p class="sub">{ay}'{sonek(ay[-4:],'de')} yenilenecek sözleşmelerin yasal artış tavanı, TÜİK'in <strong>{veri}</strong> verisindeki TÜFE 12 aylık ortalamasıdır. Henüz açıklanmadı.</p>
<section class="card"><h2>Ne bekleniyor?</h2><p>Son açıklanan oran Aralık 2026 yenilemeleri için {pct(31.13)}. Aralık ayı enflasyonu %0,8–2 aralığında gelirse tavan yaklaşık {tefe_tufe.bant()[0]} ile {tefe_tufe.bant()[1]} arasında olacak; kesin oran 4 Ocak 2027'de belli olur ve bu sayfa o gün güncellenir.</p>
{tefe_tufe.senaryo_tablosu()}
<p>Kira tutarına göre yeni kira (ortadaki sütun bugünkü Aralık oranı):</p>
<div class="scroll dar"><table><thead><tr><th>Mevcut kira</th><th class=n>{tefe_tufe.bant()[0]}</th><th class=n>%31,13</th><th class=n>{tefe_tufe.bant()[1]}</th></tr></thead><tbody>{''.join(f"<tr><td>{fmt0(k)} TL</td><td class=n>{fmt0(round(k*(1+round(tefe_tufe.senaryo(0.8)[1],2)/100)))}</td><td class=n>{fmt0(round(k*1.3113))}</td><td class=n>{fmt0(round(k*(1+round(tefe_tufe.senaryo(2.0)[1],2)/100)))}</td></tr>" for k in kiralar)}</tbody></table></div>
<p><a style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="/kira-artis-hesaplama/">Kira artış hesaplama aracı</a></p></section>"""
            desc = f"{ay} kira artış oranı 4 Ocak 2027'de açıklanacak; beklenen bant ve kira tutarına göre tahmini yeni kira tablosu."
        else:
            ort = round((t12 + u12) / 2, 2)
            body = f"""<h1>{ay} kira artış oranı: {pct(t12)}</h1>
<p class="sub">{ay}'{sonek(ay[-4:],'de')} yenilenen konut ve çatılı iş yeri kira sözleşmelerinde yasal artış tavanı <strong>{pct(t12)}</strong>. Bu, TÜİK'in {veri} bültenindeki TÜFE 12 aylık ortalamasıdır (TBK m. 344).</p>
<section class="card"><h2>Kira tutarına göre yeni kira</h2><div class="scroll"><table><thead><tr><th>Mevcut kira</th><th class=n>Artış ({pct(t12)})</th><th class=n>Yeni kira</th><th class=n>Yıllık fark</th></tr></thead><tbody>{''.join(f"<tr><td>{fmt0(k)} TL</td><td class=n>{fmt(k*t12/100)}</td><td class=n><strong>{fmt(k*(1+t12/100))}</strong></td><td class=n>{fmt(k*t12/100*12)}</td></tr>" for k in kiralar)}</tbody></table></div>
<p><a style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="{link}">Kendi kiramla hesapla</a></p></section>
<section class="card"><h2>{ay} için diğer oranlar</h2><div class="scroll"><table><tbody>
<tr><td>TÜFE 12 aylık ortalaması (yasal tavan)</td><td class=n><strong>{pct(t12)}</strong></td></tr>
<tr><td>Yıllık TÜFE ({veri})</td><td class=n>{pct(ty) if ty is not None else '—'}</td></tr>
<tr><td>Yİ-ÜFE 12 aylık ortalaması</td><td class=n>{pct(u12)}</td></tr>
<tr><td>TÜFE–ÜFE ortalaması (eski "TEFE-TÜFE")</td><td class=n>{pct(ort)}</td></tr></tbody></table></div>
<p>Sözleşmede daha düşük bir oran yazıyorsa o uygulanır; {pct(t12)}'{sonek(pct(t12),'i')} aşan her artış geçersizdir. Sözleşmede ÜFE veya "TEFE-TÜFE ortalaması" yazsa bile sonuç yasal tavanı aşamaz.</p></section>"""
            desc = f"{ay} kira artış oranı {pct(t12)} (TÜFE 12 aylık ortalaması, {veri} verisi). 10.000–75.000 TL kira için yeni kira tablosu; yıllık TÜFE ve ÜFE karşılaştırması."
        if t12 is None:
            from yilbasi import gundem; body += gundem("kira-artis-hesaplama/ocak-2027-kira-artis-orani")
        diger = " · ".join(f"<a href='/kira-artis-hesaplama/{s2}-kira-artis-orani/'>{a2}</a>" for a2, s2, *_ in KIRA if s2 != slug)
        body += f"""<section class="card"><h2>Diğer aylar</h2><p>{diger}</p><p><a href="/kira-artis-hesaplama/">Kira artış hesaplama aracı</a> · <a href="/{tefe_tufe.SLUG}/">TEFE-TÜFE oranları tablosu</a></p></section>"""
        page(full, f"{ay} Kira Artış Oranı Ne Kadar? {pct(t12) if t12 else 'Ne Zaman Açıklanacak?'}", desc, body, "kira-artis-hesaplama")
        urls.append(f"{SITE}/{full}/")
    return urls

# ---------------- Kıdem: çalışma yılına göre sayfalar ----------------
KIDEM_TAVAN = 73729.87; DAMGA = 0.00759
KIDEM_YILLAR = [1,2,3,4,5,6,7,8,9,10,12,15,20,25,30]
def ihbar_gun(yil): return 14 if yil < 0.5 else 28 if yil <= 1.5 else 42 if yil <= 3 else 56  # 4857 m.17: 8 hafta "üç yıldan fazla" için

def kidem_sayfalari(page, SITE):
    urls = []
    ucretler = [33030, 40000, 50000, 60000, 75000, 100000, 150000]
    for n in KIDEM_YILLAR:
        slug = f"kidem-tazminati-hesaplama/{n}-yil-calisan-ne-kadar-kidem-tazminati-alir"
        rows = ""
        for u in ucretler:
            esas = min(u, KIDEM_TAVAN); brut = esas * n; net = brut * (1 - DAMGA)
            ihbar = u / 30 * ihbar_gun(n)
            rows += f"<tr><td>{fmt0(u)} TL{' (tavan üstü)' if u > KIDEM_TAVAN else ''}</td><td class=n>{fmt(brut)}</td><td class=n><strong>{fmt(net)}</strong></td><td class=n>{fmt(ihbar)}</td></tr>"
        ornek = 60000; e_brut = min(ornek, KIDEM_TAVAN) * n; e_net = e_brut * (1 - DAMGA)
        body = f"""<h1>{n} yıl çalışan ne kadar kıdem tazminatı alır?</h1>
<p class="sub">{n} tam yıl çalışıp kıdem tazminatına hak kazanan işçiye, her yıl için bir aylık giydirilmiş brüt ücret ödenir: <strong>{n} × aylık brüt ücret</strong>. Aylık ücret Temmuz–Aralık 2026 tavanı olan {fmt(KIDEM_TAVAN)} TL'yi aşıyorsa hesap tavan üzerinden yapılır. Tek kesinti binde 7,59 damga vergisidir.</p>
<section class="card"><h2>Ücrete göre {n} yıllık kıdem tazminatı</h2><div class="scroll"><table><thead><tr><th>Aylık brüt ücret</th><th class=n>Brüt kıdem</th><th class=n>Net kıdem</th><th class=n>İhbar tazminatı ({ihbar_gun(n)} gün, brüt)</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">İhbar tazminatı yalnızca işveren ihbar süresi kullandırmadan çıkardığında ödenir; gelir vergisi ve damga vergisi kesilir. Kıdem süresi {n} yıl olan işçinin ihbar süresi {ihbar_gun(n)//7} haftadır{'; üç yıl aşılınca 8 haftaya çıkar' if n == 3 else ''}.</p>
<p><a style="display:inline-block;margin-top:6px;border:1px solid var(--accent);border-radius:999px;padding:8px 14px;color:var(--accent);text-decoration:none" href="/kidem-tazminati-hesaplama/?yil={n}">Kendi tarihlerim ve ücretimle hesapla</a></p></section>
<section class="card"><h2>Örnek: {fmt0(ornek)} TL brüt ücretle {n} yıl</h2><ol class="steps">
<li>Giydirilmiş aylık ücret {fmt(ornek)} TL, tavanın ({fmt(KIDEM_TAVAN)} TL) altında; hesap ücret üzerinden.</li>
<li>Brüt kıdem: {fmt(ornek)} × {n} = <strong>{fmt(e_brut)} TL</strong>.</li>
<li>Damga vergisi: {fmt(e_brut)} × ‰7,59 = {fmt(e_brut*DAMGA)} TL.</li>
<li>Net kıdem: <strong>{fmt(e_net)} TL</strong>. Artan aylar ve günler varsa oranlı eklenir.</li></ol></section>
<section class="card"><h2>Diğer süreler</h2><p>{' · '.join(f"<a href='/kidem-tazminati-hesaplama/{x}-yil-calisan-ne-kadar-kidem-tazminati-alir/'>{x} yıl</a>" for x in KIDEM_YILLAR if x != n)}</p><p><a href="/kidem-tazminati-hesaplama/">Kıdem ve ihbar tazminatı aracı</a></p></section>"""
        page(slug, f"{n} Yıl Çalışan Ne Kadar Kıdem Tazminatı Alır? (2026)",
             f"{n} yıl çalışan işçinin kıdem tazminatı: {n} × aylık brüt ücret, tavan {fmt(KIDEM_TAVAN)} TL. 33.030–150.000 TL ücretler için brüt ve net kıdem ile ihbar tazminatı tablosu.", body, "kidem-tazminati-hesaplama")
        urls.append(f"{SITE}/{slug}/")
    return urls
