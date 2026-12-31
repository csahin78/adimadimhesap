// Araçlar arası zincir: sonucun altına, mevcut girdilerle ön dolu "Devam edin" bağlantıları ekler.
(function(){
  const slug = location.pathname.split('/').filter(Boolean)[0] || '';
  const num = id => { const e = document.getElementById(id); if (!e) return 0; const v = parseFloat(String(e.value).replace(/\./g, '').replace(',', '.')); return isFinite(v) && v > 0 ? v : 0; };
  const txt = id => { const e = document.getElementById(id); return e && /^\d{2}\.\d{2}\.\d{4}$/.test(e.value) ? e.value : ''; };
  const kap = () => document.getElementById('result') || document.getElementById('sonuc') || document.getElementById('tiles');
  const heroNum = re => { const h = kap(); if (!h) return 0; const m = h.textContent.match(re); return m ? parseFloat(m[1].replace(/\./g, '').replace(',', '.')) : 0; };
  const q = o => { const p = Object.entries(o).filter(([k, v]) => v); return p.length ? '?' + p.map(([k, v]) => k + '=' + encodeURIComponent(v)).join('&') : ''; };
  const L = {
    'maas-hesaplama': () => { const b = heroNum(/Brüt maaş:?\s*([\d.]+,\d{2})/) || num('amount'), n = heroNum(/Net maaş:?\s*([\d.]+,\d{2})/); return [
      ['Bu brütle kıdem tazminatım', '/kidem-tazminati-hesaplama/' + q({brut: b})], ['Bu brütle işsizlik maaşım', '/issizlik-maasi-hesaplama/' + q({brut: b})],
      ['Fazla mesai saatim kaç TL?', '/fazla-mesai-hesaplama/' + q({brut: b})], ['Ocak 2027 zammıyla netim', '/ocak-2027-zam-hesaplama/' + q({grup: 'ozel', maas: n ? Math.round(n) : ''})], ['Kullanılmayan izin ücretim', '/yillik-izin-hesaplama/' + q({brut: b})]]; },
    'kidem-tazminati-hesaplama': () => { const b = num('brut'), g = txt('giris'); return [
      ['Bu brütün neti ne kadar?', '/maas-hesaplama/' + q({brut: b})], ['İşsizlik maaşım ne kadar olur?', '/issizlik-maasi-hesaplama/' + q({brut: b})],
      ['Kullanılmayan izin ücretim', '/yillik-izin-hesaplama/' + q({brut: b, giris: g})], ['Ne zaman emekli olurum?', '/ne-zaman-emekli-olurum/' + q({giris: g})], ['2027 kıdem tavanı ne olacak?', '/2027-kidem-tazminati-tavani/']]; },
    'issizlik-maasi-hesaplama': () => { const b = num('brut'); return [['Kıdem tazminatım ne kadar?', '/kidem-tazminati-hesaplama/' + q({brut: b})], ['Bu brütün neti', '/maas-hesaplama/' + q({brut: b})], ['Kullanılmayan izin ücretim', '/yillik-izin-hesaplama/' + q({brut: b})], ['İşsizlik maaşı şartları (rehber)', '/rehber/issizlik-maasi-sartlari-ne-kadar/']]; },
    'fazla-mesai-hesaplama': () => { const b = num('brut'); return [['Bu brütün neti', '/maas-hesaplama/' + q({brut: b})], ['Kıdem tazminatım', '/kidem-tazminati-hesaplama/' + q({brut: b})], ['Yıllık izin hakkım', '/yillik-izin-hesaplama/' + q({brut: b})]]; },
    'yillik-izin-hesaplama': () => { const b = num('brut'), g = txt('giris'); return [['Kıdem tazminatım', '/kidem-tazminati-hesaplama/' + q({brut: b, giris: g})], ['Ne zaman emekli olurum?', '/ne-zaman-emekli-olurum/' + q({giris: g})], ['Bu brütün neti', '/maas-hesaplama/' + q({brut: b})]]; },
    'ne-zaman-emekli-olurum': () => { const g = txt('giris'); return [['Askerlik / doğum borçlanması ne kadar?', '/askerlik-dogum-borclanmasi-hesaplama/' + q({giris: g})], ['Emekli maaşım ne kadar olur?', '/emekli-maasi-hesaplama/'], ['Kıdem tazminatım (aynı giriş tarihiyle)', '/kidem-tazminati-hesaplama/' + q({giris: g})], ['Ocak 2027 emekli zammı', '/ocak-2027-emekli-zammi/'], ['EYT ve emeklilik şartları (rehber)', '/rehber/ne-zaman-emekli-olurum-eyt-sartlari/']]; },
    'askerlik-dogum-borclanmasi-hesaplama': () => { return [['Eksik prim günüm var mı?', '/ne-zaman-emekli-olurum/'], ['Emekli maaşım ne kadar olur?', '/emekli-maasi-hesaplama/'], ['EYT ve emeklilik şartları (rehber)', '/rehber/ne-zaman-emekli-olurum-eyt-sartlari/']]; },
    'emekli-maasi-hesaplama': () => { const a = heroNum(/Tahmini emekli aylığı[^\d]*([\d.]+,\d{2})/); return [['Ocak 2027 zammıyla aylığım', '/ocak-2027-zam-hesaplama/' + q({grup: 'ssk', maas: a ? Math.round(a) : ''})], ['Ne zaman emekli olurum?', '/ne-zaman-emekli-olurum/'], ['Bu aylığın alım gücü', '/enflasyon-hesaplama/']]; },
    'ocak-2027-zam-hesaplama': () => [['Zamlı brütün neti', '/maas-hesaplama/'], ['2027 asgari ücret senaryoları', '/2027-asgari-ucret/'], ['Kira artışım ne kadar?', '/kira-artis-hesaplama/'], ['Paramın alım gücü', '/enflasyon-hesaplama/']],
    'kredi-hesaplama': () => { const t = heroNum(/Toplam geri ödeme[^\d]*([\d.]+,\d{2})/); return [['Aynı parayı mevduata yatırsam?', '/mevduat-faizi-hesaplama/'], ['Kredi faizi nasıl hesaplanır? (rehber)', '/rehber/kredi-faizi-nasil-hesaplanir/'], ['Enflasyon karşısında alım gücü', '/enflasyon-hesaplama/']]; },
    'mtv-hesaplama': () => [['Taşıt kredisi taksiti ne kadar?', '/kredi-hesaplama/1000000-tl-tasit-kredisi-taksiti/'], ['Araba parasını mevduata yatırsam?', '/mevduat-faizi-hesaplama/'], ['Ocak 2027 maaş zammım', '/ocak-2027-zam-hesaplama/']],
    'mevduat-faizi-hesaplama': () => { const t = num('tutar') || (window.sen && sen[0] && sen[0].tutar) || 0; return [['Getiri enflasyonu karşılıyor mu?', '/enflasyon-hesaplama/' + q({tutar: t ? Math.round(t) : ''})], ['Kredi yerine birikim?', '/kredi-hesaplama/' + q({tutar: t ? Math.round(t) : ''})]]; },
    'kira-artis-hesaplama': () => [['Kira artış oranı nasıl belirlenir? (rehber)', '/rehber/kira-artis-orani-nasil-belirlenir/'], ['Ocak 2027 kira artış oranı', '/kira-artis-hesaplama/ocak-2027-kira-artis-orani/'], ['Maaşım kiraya yetişiyor mu? (alım gücü)', '/enflasyon-hesaplama/']],
    'enflasyon-hesaplama': () => [['Mevduat faizi reel getiri', '/mevduat-faizi-hesaplama/'], ['Ocak 2027 zammı', '/ocak-2027-zam-hesaplama/'], ['Kira artış oranı', '/kira-artis-hesaplama/']],
  };
  const f = L[slug]; if (!f) return;
  let son = '';
  function ciz(){
    const r = kap(); if (!r || !r.textContent.trim()) return;
    const anc = r.closest('section') || r;
    let box = document.getElementById('zincir');
    if (!box){ box = document.createElement('section'); box.className = 'card'; box.id = 'zincir'; anc.insertAdjacentElement('afterend', box); }
    const links = f().filter(x => x[1]);
    const html = '<h2>Devam edin</h2><p class="small" style="margin-top:0">Girdiğiniz değerlerle diğer araçları açar.</p><div style="display:flex;flex-wrap:wrap;gap:8px">' + links.map(([t, u]) => `<a href="${u}" style="display:inline-block;border:1px solid var(--line);border-radius:999px;padding:8px 14px;text-decoration:none;color:var(--text)">${t} ›</a>`).join('') + '</div>';
    if (html !== son){ son = html; box.innerHTML = html; }
  }
  new MutationObserver(() => { try { ciz(); } catch(e){} }).observe(document.body, {childList: true, subtree: true, characterData: true});
  try { ciz(); } catch(e){}
})();
