import urllib.request,urllib.parse,json,sys,re
q=sys.argv[1]; n=sys.argv[2] if len(sys.argv)>2 else '20'
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName|Artist'))
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'film-research/1.0'})))
for p in d.get('query',{}).get('pages',{}).values():
    i=p['imageinfo'][0]; m=i['extmetadata']; print(i['width'],i['height'],m.get('LicenseShortName',{}).get('value'),'|',re.sub('<.*?>','',m.get('Artist',{}).get('value',''))[:30].strip(),'|',i['url'])
