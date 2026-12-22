import sys,json,urllib.request,urllib.parse
UA={'User-Agent':'film-ref/1.0'}
def api(**k):
    k.update(format='json',action='query'); return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers=UA)))
import time; seen=[]
for q in sys.argv[2:]:
    time.sleep(8); d=api(generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=25,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=330,iiextmetadatafilter='LicenseShortName|Artist')
    for p in d.get('query',{}).get('pages',{}).values():
        i=p['imageinfo'][0]
        if i['width']>=1600: seen.append(dict(t=p['title'],w=i['width'],h=i['height'],u=i['url'],th=i['thumburl'],l=i['extmetadata'].get('LicenseShortName',{}).get('value')))
json.dump(seen,open(sys.argv[1],'w'),indent=0); print(len(seen))
