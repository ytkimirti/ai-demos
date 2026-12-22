import json,subprocess,time,urllib.parse,sys
UA="film-reference-study/1.0 (generic client)"; out=[]
for q in sys.argv[2:]:
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="categorymembers",gcmtype="file",gcmlimit=40,gcmtitle='Category:'+q,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter='LicenseShortName')); d={}
    for t in range(4):
        r=subprocess.run(["curl","-s","-m","20","-A",UA,u],capture_output=True,text=True).stdout
        try: d=json.loads(r);break
        except Exception: time.sleep(10)
    n=0
    for p in d.get("query",{}).get("pages",{}).values():
        i=p["imageinfo"][0]
        if i['width']>=1200: out.append(dict(q=q,t=p['title'],w=i['width'],h=i['height'],u=i['url'],th=i.get('thumburl'),l=i['extmetadata'].get('LicenseShortName',{}).get('value'))); n+=1
    print(q,n); time.sleep(3)
json.dump(out,open(sys.argv[1],'w'),indent=0)
