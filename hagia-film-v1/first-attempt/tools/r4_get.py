import json,subprocess,time,urllib.parse,sys
UA="film-reference-study/1.0 (generic client)"
def api(**k):
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",**k))
    for t in range(4):
        try: return json.loads(subprocess.run(["curl","-s","-m","25","-A",UA,u],capture_output=True,text=True).stdout)
        except Exception: time.sleep(5)
    return {}
if sys.argv[1]=='search':
    for q in sys.argv[2:]:
        d=api(generator="search",gsrnamespace=6,gsrlimit=25,gsrsearch=q,prop="imageinfo",iiprop="size|extmetadata",iiextmetadatafilter="LicenseShortName")
        print('##',q)
        for p in d.get("query",{}).get("pages",{}).values(): i=p["imageinfo"][0]; print(i['width'],i['height'],p['title'][5:95],'|',i.get('extmetadata',{}).get('LicenseShortName',{}).get('value'))
        time.sleep(2)
else:
    for a in sys.argv[2:]:
        n,title=a.split('=',1); d=api(titles='File:'+title,prop="imageinfo",iiprop="url|extmetadata",iiurlwidth=1920,iiextmetadatafilter="LicenseShortName")
        i=next(iter(d["query"]["pages"].values()))["imageinfo"][0]; subprocess.run(["curl","-sL","-m","60","-A",UA,"-o",n+".jpg",i["thumburl"]])
        open('../photos/SOURCES.md','a').write(f"- r4/{n}.jpg: {title} ({i['extmetadata'].get('LicenseShortName',{}).get('value')}) {i['descriptionurl']}\n"); time.sleep(3)
