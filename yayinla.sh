#!/bin/sh
# Kullanım: ./yayinla.sh "commit mesajı"
# Derler, kontrol eder, sorun yoksa GitHub'a gönderir (Cloudflare Pages 1-2 dakikada yayına alır).
set -e
cd "$(dirname "$0")"
python3 -I faq_ld.py
python3 build.py > /dev/null
python3 kontrol.py
python3 -m unittest -q testler.test_araclar   # 12 aracın birim testleri; biri bile kalırsa yayın durur
git add -A
git -c user.name="Cem Şahin" -c user.email="csahin78@users.noreply.github.com" commit -qm "${1:-Güncelleme}"
git -c push.negotiate=true push -q origin main
git log --oneline -1
