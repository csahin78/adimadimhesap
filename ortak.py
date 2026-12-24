"""Yeni araç sayfaları için ortak iskelet: aynı stil, başlık, WhatsApp düğmesi. Araç gövdesi ve betiği parametre olarak verilir."""
import re, pathlib

def iskelet(title, desc, ust_etiket, h1, sub, govde, script, faq):
    css = re.search(r"<style>(.*?)</style>", pathlib.Path("kira-artis-hesaplama.html").read_text(encoding="utf-8"), re.S).group(1)
    logo = '<svg viewBox="0 0 64 64" width="30" height="30" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#2f6fdd"/><path d="M15 44 L27 32 L35 39 L49 22" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M40 22 H49 V31" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    wa = """function waBtn(){ return `<button class="wa" onclick="paylas()" aria-label="Sonucu WhatsApp'ta paylaş"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 12 12 0 0 0 4.6 4c.6.3 1.1.4 1.5.5a3.6 3.6 0 0 0 1.6.1c.5-.1 1.5-.6 1.7-1.2s.2-1.1.1-1.2-.2-.2-.4-.3z"/></svg>Sonucu WhatsApp'ta paylaş</button>`; }
function paylasMetni(){ const h = document.querySelector('#result .hero'); return document.querySelector('h1').textContent + '\\n' + [...h.querySelectorAll('div')].map(x=>x.textContent.trim()).filter(Boolean).join('\\n'); }
function paylas(){ const metin = paylasMetni() + '\\n\\nHesapla: ' + location.href.split('#')[0]; window.open('https://wa.me/?text=' + encodeURIComponent(metin), '_blank', 'noopener'); }
const fmt = n => n.toLocaleString('tr-TR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const fmt0 = n => n.toLocaleString('tr-TR', {maximumFractionDigits: 0});
const parseTR = s => { s = String(s).trim(); return /^\\d+\\.\\d{1,2}$/.test(s) ? +s : Math.max(0, parseFloat(s.replace(/\\./g,'').replace(',','.')) || 0); };
"""
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<style>{css}</style>
</head>
<body>
<header><div class="wrap"><a class="brand" href="/">{logo}Adım Adım Hesap</a><span class="small">{ust_etiket}</span></div></header>
<main class="wrap">
  <h1>{h1}</h1>
  <p class="sub">{sub}</p>
{govde}
  <section class="card"><h2>Sık sorulan sorular</h2>{faq_html}</section>
</main>
<footer>© 2026 Adım Adım Hesap</footer>
<script>
{wa}
{script}
</script>
</body>
</html>"""
