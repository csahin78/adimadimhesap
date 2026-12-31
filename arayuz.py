"""Ortak arayüz parçaları: mobil menü, ikonlar, gruplar, ortak CSS, ana sayfa gövdesi,
sayfaya özel paylaşım (OG) görselleri ve breadcrumb yapısal verisi. build.py kullanır."""
import json, pathlib, math

SITE = "https://adimadimhesap.com"
AD = "Adım Adım Hesap"

# ---------- ikonlar (24x24, çizgi) ----------
_P = {
 "maas-hesaplama": '<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6.5 9.5h.01M17.5 14.5h.01"/>',
 "ocak-2027-zam-hesaplama": '<polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/>',
 "ne-zaman-emekli-olurum": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M9 15l2 2 4-4"/>',
 "askerlik-dogum-borclanmasi-hesaplama": '<path d="M12 3l7 3v5c0 4.6-3 8.3-7 10-4-1.7-7-5.4-7-10V6z"/><path d="M12 9v6M9 12h6"/>',
 "emekli-maasi-hesaplama": '<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7"/><path d="M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
 "kidem-tazminati-hesaplama": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7M3 13h18"/>',
 "kredi-hesaplama": '<path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
 "mevduat-faizi-hesaplama": '<circle cx="7" cy="7" r="2.2"/><circle cx="17" cy="17" r="2.2"/><path d="M19 5L5 19"/>',
 "mtv-hesaplama": '<path d="M4 16v-4l2-5.2A2 2 0 0 1 7.9 5.5h8.2A2 2 0 0 1 18 6.8L20 12v4z"/><path d="M4 12h16"/><circle cx="7.5" cy="16.5" r="1.8"/><circle cx="16.5" cy="16.5" r="1.8"/>',
 "kira-artis-hesaplama": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',
 "yillik-izin-hesaplama": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 "fazla-mesai-hesaplama": '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
 "issizlik-maasi-hesaplama": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
 "enflasyon-hesaplama": '<path d="M3 3v18h18"/><polyline points="7 15 11 11 14 14 20 7"/>',
}
def ikon(slug, boy=22):
    return f'<svg viewBox="0 0 24 24" width="{boy}" height="{boy}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_P.get(slug, "")}</svg>'

GRUPLAR = [
 ("Maaş ve çalışma", ["maas-hesaplama", "ocak-2027-zam-hesaplama", "kidem-tazminati-hesaplama", "yillik-izin-hesaplama", "fazla-mesai-hesaplama", "issizlik-maasi-hesaplama"]),
 ("Emeklilik", ["ne-zaman-emekli-olurum", "askerlik-dogum-borclanmasi-hesaplama", "emekli-maasi-hesaplama"]),
 ("Kredi, birikim ve araç", ["kredi-hesaplama", "mevduat-faizi-hesaplama", "mtv-hesaplama"]),
 ("Kira ve enflasyon", ["kira-artis-hesaplama", "enflasyon-hesaplama"]),
]

KAYNAK = {
 "maas-hesaplama": "GİB, SGK", "ocak-2027-zam-hesaplama": "TÜİK, SGK, Hakem Kurulu", "ne-zaman-emekli-olurum": "506, 5510 ve 7438 sayılı Kanunlar",
 "askerlik-dogum-borclanmasi-hesaplama": "SGK, 5510 sayılı Kanun m. 41", "emekli-maasi-hesaplama": "SGK, 5510 sayılı Kanun", "kidem-tazminati-hesaplama": "İş Kanunu, Hazine ve Maliye Bakanlığı", "kredi-hesaplama": "KKDF ve BSMV mevzuatı",
 "mevduat-faizi-hesaplama": "GİB (stopaj)", "mtv-hesaplama": "197 sayılı Kanun, MTV Genel Tebliği", "kira-artis-hesaplama": "TÜİK, Borçlar Kanunu 344", "yillik-izin-hesaplama": "4857 sayılı İş Kanunu",
 "fazla-mesai-hesaplama": "4857 sayılı İş Kanunu", "issizlik-maasi-hesaplama": "İŞKUR, 4447 sayılı Kanun", "enflasyon-hesaplama": "TÜİK",
}
GUNCEL = "14.12.2026"
GUNCEL_OZEL = {s: "23.12.2026" for s in ("maas-hesaplama", "ocak-2027-zam-hesaplama", "issizlik-maasi-hesaplama", "emekli-maasi-hesaplama")}  # 2027 asgari ücret
GUNCEL_OZEL["maas-hesaplama"] = "31.12.2026"  # 2027 vergi dilimleri
GUNCEL_OZEL["kredi-hesaplama"] = "24.12.2026"  # BDDK vade sınırı
GUNCEL_OZEL["issizlik-maasi-hesaplama"] = "31.12.2026"  # 2027 tutarları
GUNCEL_OZEL["mevduat-faizi-hesaplama"] = GUNCEL_OZEL["kidem-tazminati-hesaplama"] = "28.12.2026"  # stopaj süresi notu; 2027 tavan uyarısı
GUNCEL_OZEL["askerlik-dogum-borclanmasi-hesaplama"] = "31.12.2026"
GUNCEL_OZEL["mtv-hesaplama"] = "31.12.2026"
GUNCEL_OZEL["kira-artis-hesaplama"] = "28.12.2026"  # Ocak tavanı tahmini
GUNCEL_OZEL["ne-zaman-emekli-olurum"] = "24.12.2026"  # 3.600 gün seçeneği

def guven(slug):
    if slug not in KAYNAK: return ""
    return (f'<p class="guven"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>Güncel oranlar: {GUNCEL_OZEL.get(slug, GUNCEL)} · Kaynak: {KAYNAK[slug]}</p>')

# ---------- ortak CSS (araç sayfaları + diğer sayfalar) ----------
CSS = """
  header .wrap{position:relative}
  input[type=checkbox]{width:auto;flex:none}
  .mnav{display:none;border:0!important;padding:0!important;margin:0!important;background:none}
  .mnav summary{list-style:none;display:flex;align-items:center;gap:6px;cursor:pointer;color:var(--text);font-size:.92rem;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
  .mnav summary::-webkit-details-marker{display:none}
  .mnav[open] summary{border-color:var(--accent);color:var(--accent)}
  .mnav-panel{position:absolute;left:12px;right:12px;top:calc(100% - 4px);z-index:50;background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:0 12px 32px rgba(15,20,30,.14);padding:8px 8px 10px;max-height:75vh;overflow:auto}
  .mnav-panel h4{margin:10px 10px 4px;font-size:.75rem;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
  .mnav-panel a{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:10px;color:var(--text);text-decoration:none;font-size:.95rem}
  .mnav-panel a svg{color:var(--accent);flex:none}
  .mnav-panel a.on,.mnav-panel a:active{background:var(--accent-soft);color:var(--accent)}
  @media (max-width:760px){.mnav{display:block}}

  .guven{display:inline-flex;align-items:center;gap:6px;font-size:.82rem;color:var(--ok);background:var(--ok-soft);border-radius:999px;padding:4px 11px;margin:-8px 0 18px}

  .gundem{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px 18px;margin-bottom:20px}
  .gundem-bas{display:flex;align-items:center;gap:10px;margin-bottom:12px}
  .gundem-bas h2{margin:0;font-size:1.05rem}
  .rozet{font-size:.72rem;font-weight:600;letter-spacing:.03em;color:#b4561b;background:#fdf1e7;border-radius:999px;padding:3px 9px}
  @media (prefers-color-scheme: dark){.rozet{color:#f0a36b;background:#3a2414}}
  .gundem-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
  .g-kutu{display:block;border:1px solid var(--line);border-radius:10px;padding:10px 12px;text-decoration:none;color:var(--text);background:var(--bg);transition:border-color .15s,transform .15s}
  a.g-kutu:hover{border-color:var(--accent);transform:translateY(-1px)}
  .g-kutu strong{display:block;font-size:.92rem;color:var(--accent);margin-bottom:2px}
  .g-kutu span{display:block;font-size:.8rem;color:var(--muted);line-height:1.35}
  .g-kutu.on{background:var(--accent-soft);border-color:transparent}
  .g-kutu.on strong{color:var(--text)}
  @media (max-width:760px){.gundem-grid{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;margin-right:-18px;padding-right:18px;scrollbar-width:none}.gundem-grid::-webkit-scrollbar{display:none}.g-kutu{flex:0 0 72%;scroll-snap-align:start}}

  .seg-oto{display:flex;flex-wrap:wrap;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--card)}
  .seg-oto button{flex:1 1 auto;min-height:44px;padding:8px 10px;border:0;border-right:1px solid var(--line);background:transparent;color:var(--muted);cursor:pointer;font:inherit;font-size:.92rem}
  .seg-oto button:last-child{border-right:0}
  .seg-oto button.on{background:var(--accent);color:#fff}

  .baglam{margin-top:8px;font-size:.88rem;color:var(--muted)}
  .baglam strong{color:var(--text)}
  .tazele{animation:tazele .7s ease}
  @keyframes tazele{0%{background:var(--accent-soft);box-shadow:0 0 0 4px var(--accent-soft)}100%{box-shadow:0 0 0 0 transparent}}

  #sonucCubuk{position:fixed;left:0;right:0;bottom:0;z-index:40;display:none;align-items:center;gap:10px;padding:10px 16px calc(10px + env(safe-area-inset-bottom));background:var(--card);border-top:1px solid var(--line);box-shadow:0 -6px 20px rgba(15,20,30,.08)}
  #sonucCubuk .sk{font-size:.75rem;color:var(--muted);line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #sonucCubuk .sv{font-size:1.15rem;font-weight:700;color:var(--accent);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #sonucCubuk .sm{flex:1;min-width:0}
  #sonucCubuk button{flex:none;border:1px solid var(--accent);color:var(--accent);background:transparent;border-radius:999px;padding:8px 14px;font:inherit;font-size:.88rem;cursor:pointer}
  @media (max-width:760px){
    h1{font-size:1.32rem;line-height:1.3;margin-top:18px}
    .sub{font-size:.95rem}
    body.cubuk-var{padding-bottom:72px}
  }
"""

# ---------- diğer sayfalar için ek CSS (ana sayfa, rehber, otomatik sayfalar) ----------
SAYFA_CSS = """
  .araclar{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
  .arac{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;text-decoration:none;color:var(--text);transition:border-color .15s,transform .15s,box-shadow .15s}
  .arac:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:0 8px 22px rgba(47,111,221,.10)}
  .arac .ikon{width:40px;height:40px;border-radius:10px;background:var(--accent-soft);color:var(--accent);display:flex;align-items:center;justify-content:center;margin-bottom:10px;font-size:1.2rem}
  .arac h3{margin:0 0 4px;font-size:1.02rem;color:var(--text)}
  .arac p{margin:0;font-size:.9rem;color:var(--muted);flex:1}
  .arac .git{margin-top:10px;font-size:.88rem;font-weight:600;color:var(--accent)}
  .arac .ornek{margin-top:8px;font-size:.85rem;color:var(--text);background:var(--bg);border-radius:8px;padding:6px 9px}
  .one-cikan{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin-bottom:8px}
  .one-cikan .arac{padding:20px;border-width:1.5px}
  @media (max-width:760px){#araclar .arac{display:grid;grid-template-columns:40px 1fr;column-gap:12px;align-items:start;padding:12px 14px}#araclar .arac .ikon{grid-row:span 2;margin:0}#araclar .arac h3{margin:0 0 2px}#araclar .arac p{margin:0}#araclar .arac .git{display:none}#araclar .araclar{gap:8px}.one-cikan .arac{padding:16px}}
  .one-cikan .arac h3{font-size:1.12rem}
  .bolum{font-size:1.05rem;margin:26px 0 12px;display:flex;align-items:center;gap:8px}
  .bolum small{font-weight:400;color:var(--muted);font-size:.85rem}
  .giris{padding:6px 0 4px}
  .giris h1{margin-bottom:6px}
  .ara{position:relative;margin:16px 0 12px}
  .ara svg{position:absolute;left:14px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none}
  .ara input{width:100%;font:inherit;font-size:1rem;padding:14px 14px 14px 44px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--text);outline:none}
  .ara input:focus{border-color:var(--accent);box-shadow:0 0 0 4px var(--accent-soft)}
  .oneriler{position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:30;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 30px rgba(15,20,30,.12);overflow:hidden;display:none}
  .oneriler a{display:flex;gap:10px;align-items:center;padding:11px 14px;color:var(--text);text-decoration:none;border-top:1px solid var(--line);font-size:.95rem}
  .oneriler a:first-child{border-top:0}
  .oneriler a.sec,.oneriler a:hover{background:var(--accent-soft)}
  .oneriler a small{color:var(--muted);margin-left:auto;font-size:.8rem;white-space:nowrap}
  .cipler{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:22px}
  .cipler a{font-size:.86rem;color:var(--text);text-decoration:none;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:7px 12px}
  .cipler a:hover{border-color:var(--accent);color:var(--accent)}
  .prose p{margin:0 0 12px}
  @media (max-width:760px){.cipler{flex-wrap:nowrap;overflow-x:auto;margin-right:-20px;padding-right:20px;scrollbar-width:none}.cipler a{white-space:nowrap}}
"""

HAMBURGER = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'

def mobil_menu(araclar, active):
    ad = {s: m for _, s, m, _, _ in araclar}
    parca = []
    for g, slugs in GRUPLAR:
        parca.append(f"<h4>{g}</h4>" + "".join(f'<a href="/{s}/"{" class=on" if s == active else ""}>{ikon(s, 18)}{ad[s]}</a>' for s in slugs if s in ad))
    parca.append('<h4>Diğer</h4><a href="/rehber/">' + ikon("issizlik-maasi-hesaplama", 18).replace(_P["issizlik-maasi-hesaplama"], '<path d="M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>') + 'Rehber yazıları</a><a href="/">' + ikon("kira-artis-hesaplama", 18) + 'Ana sayfa</a>')
    js = "<script>document.addEventListener('click',function(e){var d=document.querySelector('.mnav');if(d&&d.open&&!d.contains(e.target))d.open=false});</script>"
    return f'<details class="mnav"><summary aria-label="Araçlar menüsü">{HAMBURGER}Araçlar</summary><div class="mnav-panel">{"".join(parca)}</div></details>{js}'

# ---------- ana sayfa ----------
ARA_IKON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'

def ana_sayfa(araclar, gundem_html, ornekler, ara_veri, cipler):
    ad = {s: (m, d) for _, s, m, d, _ in araclar}
    def kart(s, ornek=None):
        m, d = ad[s]
        o = f'<span class="ornek">{ornek}</span>' if ornek else ""
        return f'<a class="arac" href="/{s}/"><span class="ikon">{ikon(s)}</span><h3>{m}</h3><p>{d}</p>{o}<span class="git">Hesapla →</span></a>'
    one = "".join(kart(s, ornekler.get(s)) for s in ["maas-hesaplama", "ne-zaman-emekli-olurum", "ocak-2027-zam-hesaplama"])
    gruplar = "".join(f'<h2 class="bolum">{g}</h2><div class="araclar">' + "".join(kart(s) for s in slugs if s in ad) + "</div>" for g, slugs in GRUPLAR)
    cip = "".join(f'<a href="{u}">{t}</a>' for t, u in cipler)
    js = """<script>
(function(){
  const V = %s;
  const kut = document.getElementById('ara'), liste = document.getElementById('oneriler');
  const nor = s => s.toLocaleLowerCase('tr-TR').replace(/ı/g,'i').replace(/ş/g,'s').replace(/ğ/g,'g').replace(/ü/g,'u').replace(/ö/g,'o').replace(/ç/g,'c').replace(/â/g,'a');
  const tl = n => n.toLocaleString('tr-TR');
  let sec = 0, son = [];
  function bul(q){
    const n = nor(q.trim()); if (!n) return [];
    const out = [];
    const sayi = (q.match(/\\d[\\d.]*/) || [''])[0].replace(/\\./g, ''), x = parseInt(sayi);
    if (sayi.length === 4 && x >= 1976 && x <= 2026 && !/tl|kredi|kira|maas|mevduat/.test(n)) out.push([x + ' girişli ne zaman emekli olur?', '/ne-zaman-emekli-olurum/' + x + '-girisli-ne-zaman-emekli-olur/', 'Emeklilik']);
    if (x >= 1000 && !(sayi.length === 4 && x >= 1976 && x <= 2026 && !/tl/.test(n))) {
      if (/kredi|taksit/.test(n)) out.push([tl(x) + ' TL kredi taksiti', '/kredi-hesaplama/?tutar=' + x, 'Kredi']);
      else if (/mevduat|faiz|getiri/.test(n)) out.push([tl(x) + ' TL mevduat getirisi', '/mevduat-faizi-hesaplama/?tutar=' + x, 'Mevduat']);
      else if (/kira/.test(n)) out.push([tl(x) + ' TL kiranın yeni tutarı', '/kira-artis-hesaplama/?kira=' + x, 'Kira']);
      else if (/net/.test(n)) out.push(['Net ' + tl(x) + ' TL maaşın brütü', '/maas-hesaplama/?net=' + x, 'Maaş']);
      else { out.push([tl(x) + ' TL brüt maaş net ne kadar?', '/maas-hesaplama/?brut=' + x, 'Maaş']); out.push([tl(x) + ' TL brütle kıdem tazminatı', '/kidem-tazminati-hesaplama/?brut=' + x, 'Kıdem']); }
    }
    const kel = n.split(/\\s+/).filter(k => k && !/^\\d/.test(k));
    if (kel.length) for (const v of V) { const h = nor(v[0] + ' ' + (v[3] || '')); if (kel.every(k => h.includes(k))) out.push(v); }
    return out.slice(0, 7);
  }
  function ciz(){
    son = bul(kut.value); sec = 0;
    if (!son.length){ liste.style.display = 'none'; return; }
    liste.innerHTML = son.map((v, i) => `<a href="${v[1]}"${i === 0 ? ' class="sec"' : ''}>${v[0]}<small>${v[2]}</small></a>`).join('');
    liste.style.display = 'block';
  }
  kut.addEventListener('input', ciz);
  kut.addEventListener('focus', ciz);
  kut.addEventListener('keydown', e => {
    if (!son.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp'){ e.preventDefault(); sec = (sec + (e.key === 'ArrowDown' ? 1 : son.length - 1)) %% son.length; [...liste.children].forEach((a, i) => a.classList.toggle('sec', i === sec)); }
    if (e.key === 'Enter'){ e.preventDefault(); location.href = son[sec][1]; }
    if (e.key === 'Escape'){ liste.style.display = 'none'; }
  });
  document.addEventListener('click', e => { if (!e.target.closest('.ara')) liste.style.display = 'none'; });
})();
</script>""" % json.dumps(ara_veri, ensure_ascii=False)
    return f"""<section class="giris">
<h1>Adım adım hesaplama araçları</h1>
<p class="sub">Maaş, emeklilik, tazminat, kredi ve kira: sonucu ve sonucun nasıl çıktığını gösteren, güncel oranlı araçlar.</p>
<div class="ara">{ARA_IKON}<input id="ara" type="search" placeholder="Örn. 60000 brüt, 1999 girişli, kredi" autocomplete="off" aria-label="Araçlarda ara"><div class="oneriler" id="oneriler" role="listbox"></div></div>
<div class="cipler">{cip}</div>
</section>
{gundem_html}
<h2 class="bolum">En çok kullanılanlar</h2>
<div class="one-cikan">{one}</div>
<div id="araclar">{gruplar}</div>
{js}"""

# ---------- breadcrumb ----------
def breadcrumb(slug, title, arac_adlari):
    if not slug: return ""
    items = [("Ana sayfa", SITE + "/")]
    parca = slug.split("/")
    if len(parca) > 1:
        ust = parca[0]
        items.append((arac_adlari.get(ust, "Rehber" if ust == "rehber" else ust), f"{SITE}/{ust}/"))
    items.append((arac_adlari.get(slug, title), f"{SITE}/{slug}/"))
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
    return f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

# ---------- OG görselleri ----------
OG_KUYRUK = {}
def og_ad(slug): return (slug.replace("/", "--") or "ana")
def og_kaydet(slug, title, desc):
    OG_KUYRUK[og_ad(slug)] = (title, desc)
    return f"{SITE}/og/{og_ad(slug)}.png"

def _yuvarlak(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def _sar(c, metin, genislik):
    satirlar, s = [], ""
    for k in metin.split():
        d = (s + " " + k).strip()
        if c.text_extents(d)[4] > genislik and s: satirlar.append(s); s = k
        else: s = d
    if s: satirlar.append(s)
    return satirlar

def og_uret(cikti_dizin):
    import cairocffi as cairo
    d = pathlib.Path(cikti_dizin); d.mkdir(parents=True, exist_ok=True)
    W, H = 1200, 630
    for ad, (title, desc) in OG_KUYRUK.items():
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
        c.set_source_rgb(0.933, 0.953, 0.984); c.paint()
        _yuvarlak(c, 40, 40, W - 80, H - 80, 28); c.set_source_rgb(1, 1, 1); c.fill()
        c.save(); _yuvarlak(c, 40, 40, W - 80, H - 80, 28); c.clip(); c.set_source_rgb(0.184, 0.435, 0.867); c.rectangle(40, 40, W - 80, 10); c.fill(); c.restore()
        # logo
        _yuvarlak(c, 90, 92, 56, 56, 13); c.set_source_rgb(0.184, 0.435, 0.867); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        k = 56 / 64
        c.move_to(90 + 15 * k, 92 + 44 * k); c.line_to(90 + 27 * k, 92 + 32 * k); c.line_to(90 + 35 * k, 92 + 39 * k); c.line_to(90 + 49 * k, 92 + 22 * k); c.stroke()
        c.move_to(90 + 40 * k, 92 + 22 * k); c.line_to(90 + 49 * k, 92 + 22 * k); c.line_to(90 + 49 * k, 92 + 31 * k); c.stroke()
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
        c.set_source_rgb(0.184, 0.435, 0.867); c.move_to(162, 131); c.show_text(AD)
        # başlık
        gen = W - 180
        for fs in (60, 54, 48, 42):
            c.set_font_size(fs); st = _sar(c, title, gen)
            if len(st) <= 3: break
        st = st[:4]
        y = 205 + fs * 0.25
        c.set_source_rgb(0.122, 0.141, 0.188)
        for t in st: y += fs * 1.18; c.move_to(90, y); c.show_text(t)
        # açıklama
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(27)
        ds = _sar(c, desc, gen)
        kalan = max(0, int((H - 120 - (y + 26)) // 37))
        if len(ds) > kalan and kalan > 0:
            ds = ds[:kalan]; ds[-1] = ds[-1].rstrip(".,;:") + "…"
        else: ds = ds[:kalan]
        c.set_source_rgb(0.42, 0.447, 0.502); y += 22
        for t in ds: y += 37; c.move_to(90, y); c.show_text(t)
        # alt bilgi
        c.set_font_size(24); c.set_source_rgb(0.42, 0.447, 0.502); c.move_to(90, H - 78); c.show_text("adimadimhesap.com · adım adım açıklamalı hesap")
        import io
        from PIL import Image
        buf = io.BytesIO(); s.write_to_png(buf); buf.seek(0)
        Image.open(buf).convert("RGB").quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(d / f"{ad}.png", optimize=False)
    return len(OG_KUYRUK)
