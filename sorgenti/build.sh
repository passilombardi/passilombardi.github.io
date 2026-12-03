# Costruisce sorgenti/index.html (la pagina) e ../index.html (il sito, con manifest, icone e sw)
cd "$(dirname "$0")"
python3 - <<'PY'
import re
h=open('head_v4.html').read();s=open('script_v4.js').read()
for k,f in [('LUOGHI','luoghi.js'),('ESERCIZI','esercizi.js'),('GIOCHI','giochi.js'),('MAPPA','mappa.js')]:
    s=s.replace('/*'+k+'*/',open(f).read())
pag=h+'\n'+s
open('index.html','w').write(pag)
# sul sito: titolo, carattere e descrizione stanno nella <head>
corpo=re.sub(r'^<title>.*?</title>\n<meta name="claude:viewport-fit-sides"[^>]*>\n<link rel="stylesheet"[^>]*>\n','',pag)
assert corpo!=pag
d='Passi Lombardi: la guida a voce per camminare, correre e pedalare in Lombardia.'
testa=f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Passi Lombardi</title><meta name="description" content="{d}">
<meta name="theme-color" content="#0f766e" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#151d19" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="Passi Lombardi"><meta property="og:description" content="{d}"><meta property="og:type" content="website"><meta property="og:url" content="https://passilombardi.github.io/"><meta property="og:image" content="https://passilombardi.github.io/icona-512.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Passi">
<link rel="manifest" href="manifest.json"><link rel="icon" href="icona-192.png"><link rel="apple-touch-icon" href="icona-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Atkinson+Hyperlegible:wght@400;700&display=swap">
<style>*{{box-sizing:border-box}}html,body{{margin:0}}</style></head><body>
'''
open('../index.html','w').write(testa+corpo+'\n</body></html>\n')
PY
