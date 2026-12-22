import json,urllib.request,subprocess,time,os,sys
c=json.load(open(sys.argv[1])); os.chdir(sys.argv[2]); os.makedirs('t',exist_ok=True); ok=[]
for i,x in enumerate(c[:int(sys.argv[3])]):
    if not os.path.exists(f't/{i}.jpg'):
        for k in range(3):
            try: open(f't/{i}.jpg','wb').write(urllib.request.urlopen(urllib.request.Request(x['th'],headers={'User-Agent':'film-ref/1.0'})).read()); break
            except Exception as e: time.sleep(15)
        time.sleep(1.2)
    if os.path.exists(f't/{i}.jpg') and os.path.getsize(f't/{i}.jpg')>999: ok.append(f't/{i}.jpg')
subprocess.run(['montage','-label','%t']+ok+['-tile','12x','-geometry','165x120+2+2','sheet.jpg']); print(len(ok))
