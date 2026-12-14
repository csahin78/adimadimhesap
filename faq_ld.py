"""Her sayfadaki <details><summary>Soru</summary><p>Cevap</p></details> bloklarından FAQPage JSON-LD üretip <head>'e ekler (varsa yeniler)."""
import re, json, pathlib, html

for p in pathlib.Path('.').glob('*.html'):
    s = p.read_text(encoding='utf-8')
    qa = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', s, re.S)
    if not qa: continue
    strip = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qa]}
    block = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', block + '\n</head>', 1)
    p.write_text(s, encoding='utf-8')
    print(p.name, len(qa), 'soru')
