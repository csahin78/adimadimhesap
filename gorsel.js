// Sonucu görsel olarak kaydet: #result içindeki WhatsApp butonunun yanına eklenir; paylasMetni() satırlarından 1080×1080 PNG üretir.
(function(){
  const IKON = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>';
  function btn(){ const b = document.createElement('button'); b.className = 'wa gorsel'; b.type = 'button'; b.setAttribute('aria-label', 'Sonucu görsel olarak kaydet'); b.innerHTML = IKON + 'Görsel olarak kaydet'; b.onclick = indir; return b; }
  function ekle(){ document.querySelectorAll('button.wa[onclick="paylas()"]').forEach(w => { const n = w.nextElementSibling; if (!n || !n.classList.contains('gorsel')) w.insertAdjacentElement('afterend', btn()); }); }
  if (typeof paylasMetni === 'function'){ new MutationObserver(ekle).observe(document.body, {childList: true, subtree: true}); ekle(); }
  function sar(ctx, metin, maxW){ const out = []; for (const par of String(metin).split('\n')){ let satir = ''; for (const k of par.split(' ')){ const d = satir ? satir + ' ' + k : k; if (ctx.measureText(d).width > maxW && satir){ out.push(satir); satir = k; } else satir = d; } out.push(satir); } return out; }
  async function indir(){
    const satirlar = paylasMetni().split('\n').map(s => s.trim()).filter(Boolean);
    const baslik = satirlar[0] || document.title, etiket = satirlar[1] || '', deger = satirlar[2] || '', kalan = satirlar.slice(3);
    const W = 1080, H = 1080, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    x.fillStyle = '#eef3fb'; x.fillRect(0, 0, W, H);
    x.fillStyle = '#ffffff'; x.beginPath(); x.roundRect(60, 60, W-120, H-120, 36); x.fill();
    x.fillStyle = '#2f6fdd'; x.beginPath(); x.roundRect(60, 60, W-120, 14, [36,36,0,0]); x.fill();
    const F = 'system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
    let y = 150; x.fillStyle = '#1b2430'; x.font = '600 44px ' + F;
    for (const s of sar(x, baslik, W-240).slice(0, 3)){ x.fillText(s, 120, y); y += 56; }
    y += 30; x.fillStyle = '#5b6b7f'; x.font = '400 34px ' + F;
    for (const s of sar(x, etiket, W-240).slice(0, 2)){ x.fillText(s, 120, y); y += 44; }
    y += 40; x.fillStyle = '#2f6fdd'; let fs = 110; x.font = '800 ' + fs + 'px ' + F;
    while (x.measureText(deger).width > W-260 && fs > 40){ fs -= 6; x.font = '800 ' + fs + 'px ' + F; }
    x.fillText(deger, 120, y + fs*0.8); y += fs + 50;
    x.fillStyle = '#1b2430'; x.font = '400 32px ' + F;
    for (const s of sar(x, kalan.join('\n'), W-240).slice(0, 8)){ if (y > H-220) break; x.fillText(s, 120, y); y += 44; }
    // alt bilgi
    x.fillStyle = '#2f6fdd'; x.beginPath(); x.roundRect(120, H-180, 56, 56, 12); x.fill();
    x.strokeStyle = '#fff'; x.lineWidth = 5; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(133, H-142); x.lineTo(144, -0 + H-153); x.lineTo(151, H-147); x.lineTo(163, H-162); x.stroke(); x.beginPath(); x.moveTo(155, H-162); x.lineTo(163, H-162); x.lineTo(163, H-154); x.stroke();
    x.fillStyle = '#1b2430'; x.font = '700 34px ' + F; x.fillText('adimadimhesap.com', 196, H-140);
    x.fillStyle = '#5b6b7f'; x.font = '400 26px ' + F; x.fillText(location.pathname.replace(/\/$/, '').split('/').pop().replace(/-/g, ' ') + ' · ' + new Date().toLocaleDateString('tr-TR'), 196, H-104);
    const blob = await new Promise(r => c.toBlob(r, 'image/png'));
    const ad = 'adimadimhesap-' + (location.pathname.replace(/\/$/, '').split('/').pop() || 'sonuc') + '.png';
    const dosya = new File([blob], ad, {type: 'image/png'});
    if (navigator.canShare && navigator.canShare({files: [dosya]})){ try { await navigator.share({files: [dosya], title: baslik}); return; } catch(e){ if (e.name === 'AbortError') return; } }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = ad; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
})();
