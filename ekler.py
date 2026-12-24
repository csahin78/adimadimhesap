"""Sayıya gelen Türkçe ekler: sonek("2026","de") → "da", sonek("31,13","i") → "ü", sonek("60","dir") → "tır".
JS karşılığı (aynı tablo) donem.js() ile araç sayfalarının <head> bölümüne konur."""
import json

#        de    dir    i     e     in
TABLO = {
 "1": ("de", "dir", "i",  "e",  "in"),  "2": ("de", "dir", "yi", "ye", "nin"), "3": ("te", "tür", "ü", "e", "ün"),
 "4": ("te", "tür", "ü",  "e",  "ün"),  "5": ("te", "tir", "i",  "e",  "in"),  "6": ("da", "dır", "yı", "ya", "nın"),
 "7": ("de", "dir", "yi", "ye", "nin"), "8": ("de", "dir", "i",  "e",  "in"),  "9": ("da", "dur", "u", "a", "un"),
 "10": ("da", "dur", "u", "a",  "un"),  "20": ("de", "dir", "yi", "ye", "nin"), "30": ("da", "dur", "u", "a", "un"),
 "40": ("ta", "tır", "ı", "a",  "ın"),  "50": ("de", "dir", "yi", "ye", "nin"), "60": ("ta", "tır", "ı", "a", "ın"),
 "70": ("te", "tir", "i", "e",  "in"),  "80": ("de", "dir", "i",  "e",  "in"),  "90": ("da", "dır", "ı", "a", "ın"),
 "00": ("de", "dür", "ü", "e",  "ün"),  "000": ("de", "dir", "i", "e", "in"),   "000000": ("da", "dur", "u", "a", "un"), "0": ("da", "dır", "ı", "a", "ın"),
}
SIRA = {"de": 0, "dir": 1, "i": 2, "e": 3, "in": 4}

def sonek(s, tur):
    s = str(s).strip().lstrip("%")
    s = s.split(",")[-1] if "," in s else s.replace(".", "")
    for n in ("000000", "000", "00"):
        if len(s) > len(n) and s.endswith(n): return TABLO[n][SIRA[tur]]
    return TABLO[s[-2:] if len(s) > 1 and s[-1] == "0" else s[-1]][SIRA[tur]]

JS = ("var EKLER = " + json.dumps(TABLO, ensure_ascii=False) + "; function sonek(s, tur){ s = String(s).trim().replace(/^.*[ %]/, ''); "
      "s = s.includes(',') ? s.split(',').pop() : s.replace(/\\./g, ''); const i = {de:0, dir:1, i:2, e:3, in:4}[tur]; "
      "for (const n of ['000000', '000', '00']) if (s.length > n.length && s.endsWith(n)) return EKLER[n][i]; "
      "return EKLER[s.length > 1 && s.endsWith('0') ? s.slice(-2) : s.slice(-1)][i]; }")
