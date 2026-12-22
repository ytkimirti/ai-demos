import re,sys,urllib.request,urllib.parse,html
for q in sys.argv[1:]:
    u='https://freesound.org/search/?'+urllib.parse.urlencode({'q':q,'f':'license:"Creative Commons 0"','s':'Downloads (most first)'}); d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})).read().decode(); print('##',q,len(d))
    for m in list(re.finditer(r'<div[^>]*data-mp3="[^"]*"[^>]*>',d))[:7] or []:
        a=dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"',m.group(0))); print(a.get('sound-id'),a.get('title'),a.get('duration'),a.get('mp3'))
