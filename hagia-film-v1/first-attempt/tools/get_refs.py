import json,subprocess,time,urllib.parse
UA="film-reference-study/1.0 (generic client)"
qs=[("Hagia Sophia Sultan Ahmed Mosque aerial",3),("Hagia Sophia ground plan",3),("Hagia Sophia Istanbul exterior",5),("Hagia Sophia section drawing",3),("Hagia Sophia interior dome pendentives",3),("Hagia Sophia from Sultanahmet square",2)]
i=0
for q,n in qs:
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="search",gsrnamespace=6,gsrlimit=n,gsrsearch=q,prop="imageinfo",iiprop="url",iiurlwidth=960))
    for t in range(3):
        r=subprocess.run(["curl","-s","-m","20","-A",UA,u],capture_output=True,text=True).stdout
        try: d=json.loads(r);break
        except Exception: time.sleep(6);d={}
    for p in d.get("query",{}).get("pages",{}).values():
        tu=p["imageinfo"][0].get("thumburl","").split("?")[0]
        subprocess.run(["curl","-s","-m","20","-A",UA,"-o",f"dl/{i:02d}.jpg",tu]);print(i,p["title"]);i+=1;time.sleep(1)
    time.sleep(2)
