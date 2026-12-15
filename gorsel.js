// Paylaşım satırı: WhatsApp (metin) + Facebook (link) + Instagram/görsel (PNG) + görseli kopyala. #result içindeki WhatsApp butonunun yanına eklenir.
(function(){
  if (typeof paylasMetni !== 'function') return;
  const I = {
    fb: '<svg viewBox="0 0 24 24" width="18" height="18" style="fill:#1877f2;stroke:none"><path d="M13.5 22v-8h2.7l.4-3.2h-3.1V8.8c0-.9.3-1.6 1.6-1.6h1.7V4.4c-.3 0-1.3-.1-2.5-.1-2.5 0-4.1 1.5-4.1 4.2v2.3H7.4V14h2.8v8h3.3z"/></svg>',
    ig: '<svg viewBox="0 0 24 24" width="18" height="18" style="fill:none;stroke:#e1306c" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" style="fill:#e1306c"/></svg>',
    dl: '<svg viewBox="0 0 24 24" width="18" height="18" style="fill:none;stroke:currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    cp: '<svg viewBox="0 0 24 24" width="18" height="18" style="fill:none;stroke:currentColor" stroke-width="2"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>'
  };
  const mobilPaylasim = () => !!(navigator.canShare && navigator.canShare({files: [new File([new Blob()], 'a.png', {type: 'image/png'})]}));
  function b(cls, ikon, metin, fn, etiket){ const x = document.createElement('button'); x.className = 'wa ' + cls; x.type = 'button'; x.setAttribute('aria-label', etiket || metin); x.innerHTML = ikon + metin; x.onclick = fn; return x; }
  function ekle(){
    document.querySelectorAll('button.wa[onclick="paylas()"]').forEach(w => {
      if (w.parentElement && w.parentElement.classList.contains('paylas-satiri')) return;
      const satir = document.createElement('div'); satir.className = 'paylas-satiri'; satir.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px;align-items:center';
      w.replaceWith(satir); w.style.marginTop = '14px'; satir.appendChild(w);
      satir.appendChild(b('fb', I.fb, 'Facebook', facebook, "Facebook'ta paylaş"));
      satir.appendChild(b('ig', I.ig, 'Instagram', instagram, "Instagram'da görsel olarak paylaş"));
      satir.appendChild(b('gorsel', I.dl, mobilPaylasim() ? 'Görseli paylaş / kaydet' : 'Görseli indir', gorselPaylas));
      if (navigator.clipboard && window.ClipboardItem && !mobilPaylasim()) satir.appendChild(b('kopyala', I.cp, 'Görseli kopyala', kopyala));
      satir.querySelectorAll('button').forEach(x => x.style.marginTop = '14px');
    });
  }
  new MutationObserver(ekle).observe(document.body, {childList: true, subtree: true}); ekle();

  function bildir(m){ let t = document.getElementById('paylasToast'); if (!t){ t = document.createElement('div'); t.id = 'paylasToast'; t.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--text,#1b2430);color:var(--bg,#fff);padding:10px 16px;border-radius:10px;font-size:14px;z-index:99;max-width:90vw;text-align:center;box-shadow:0 6px 20px rgba(0,0,0,.2)'; document.body.appendChild(t); } t.textContent = m; t.style.display = 'block'; clearTimeout(t._z); t._z = setTimeout(() => t.style.display = 'none', 4500); }
  const sayfaURL = () => location.href.split('#')[0];
  function facebook(){ window.open('https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(sayfaURL()), '_blank', 'noopener,width=600,height=500'); }
  async function instagram(){
    const d = await dosya();
    if (mobilPaylasim()){ try { await navigator.share({files: [d], title: baslik()}); return; } catch(e){ if (e.name === 'AbortError') return; } }
    indir(d); bildir("Görsel indirildi. Instagram'da yeni gönderi veya hikâye açıp galeriden bu görseli seçin.");
  }
  async function gorselPaylas(){
    const d = await dosya();
    if (mobilPaylasim()){ try { await navigator.share({files: [d], title: baslik()}); return; } catch(e){ if (e.name === 'AbortError') return; } }
    indir(d); bildir('Görsel indirildi: ' + d.name);
  }
  async function kopyala(){
    try { const d = await dosya(); await navigator.clipboard.write([new ClipboardItem({'image/png': d})]); bildir('Görsel panoya kopyalandı; Facebook, WhatsApp Web veya e-postaya yapıştırabilirsiniz.'); }
    catch(e){ const d = await dosya(); indir(d); bildir('Kopyalama desteklenmedi, görsel indirildi.'); }
  }
  function indir(d){ const a = document.createElement('a'); a.href = URL.createObjectURL(d); a.download = d.name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000); }
  const baslik = () => (paylasMetni().split('\n')[0] || document.title).trim();
  function sar(ctx, metin, maxW){ const out = []; for (const par of String(metin).split('\n')){ let satir = ''; for (const k of par.split(' ')){ const d = satir ? satir + ' ' + k : k; if (ctx.measureText(d).width > maxW && satir){ out.push(satir); satir = k; } else satir = d; } out.push(satir); } return out; }
  async function dosya(){
    const satirlar = paylasMetni().split('\n').map(s => s.trim()).filter(Boolean);
    const bas = satirlar[0] || document.title, etiket = satirlar[1] || '', deger = satirlar[2] || '', kalan = satirlar.slice(3);
    const W = 1080, H = 1080, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    x.fillStyle = '#eef3fb'; x.fillRect(0, 0, W, H);
    x.fillStyle = '#ffffff'; x.beginPath(); x.roundRect(60, 60, W-120, H-120, 36); x.fill();
    x.fillStyle = '#2f6fdd'; x.beginPath(); x.roundRect(60, 60, W-120, 14, [36,36,0,0]); x.fill();
    const F = 'system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
    let y = 150; x.fillStyle = '#1b2430'; x.font = '600 44px ' + F;
    for (const s of sar(x, bas, W-240).slice(0, 3)){ x.fillText(s, 120, y); y += 56; }
    y += 30; x.fillStyle = '#5b6b7f'; x.font = '400 34px ' + F;
    for (const s of sar(x, etiket, W-240).slice(0, 2)){ x.fillText(s, 120, y); y += 44; }
    y += 40; x.fillStyle = '#2f6fdd'; let fs = 110; x.font = '800 ' + fs + 'px ' + F;
    while (x.measureText(deger).width > W-260 && fs > 40){ fs -= 6; x.font = '800 ' + fs + 'px ' + F; }
    x.fillText(deger, 120, y + fs*0.8); y += fs + 50;
    x.fillStyle = '#1b2430'; x.font = '400 32px ' + F;
    for (const s of sar(x, kalan.join('\n'), W-240).slice(0, 8)){ if (y > H-220) break; x.fillText(s, 120, y); y += 44; }
    x.fillStyle = '#2f6fdd'; x.beginPath(); x.roundRect(120, H-180, 56, 56, 12); x.fill();
    x.strokeStyle = '#fff'; x.lineWidth = 5; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(133, H-142); x.lineTo(144, H-153); x.lineTo(151, H-147); x.lineTo(163, H-162); x.stroke(); x.beginPath(); x.moveTo(155, H-162); x.lineTo(163, H-162); x.lineTo(163, H-154); x.stroke();
    x.fillStyle = '#1b2430'; x.font = '700 34px ' + F; x.fillText('adimadimhesap.com', 196, H-140);
    x.fillStyle = '#5b6b7f'; x.font = '400 26px ' + F; x.fillText(location.pathname.replace(/\/$/, '').split('/').pop().replace(/-/g, ' ') + ' · ' + new Date().toLocaleDateString('tr-TR'), 196, H-104);
    const blob = await new Promise(r => c.toBlob(r, 'image/png'));
    return new File([blob], 'adimadimhesap-' + (location.pathname.replace(/\/$/, '').split('/').pop() || 'sonuc') + '.png', {type: 'image/png'});
  }
})();
