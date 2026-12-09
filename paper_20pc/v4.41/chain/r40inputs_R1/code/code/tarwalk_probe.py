import urllib.request, sys, time
url=sys.argv[1]; n=int(sys.argv[2])
def octal(b):
    s=b.split(b'\0',1)[0].strip(); return int(s,8) if s else 0
off=0; t0=time.time(); k=0
while k<n:
    req=urllib.request.Request(url,headers={'Range':'bytes=%d-'%off})
    with urllib.request.urlopen(req,timeout=60) as r:
        h=r.read(512)
    if len(h)<512 or h[:1]==b'\0': print('end',off); break
    name=h[:100].split(b'\0',1)[0].decode(); pre=h[345:500].split(b'\0',1)[0].decode(); sz=octal(h[124:136])
    print(k, off, sz, (pre+'/' if pre else '')+name, round(time.time()-t0,1), flush=True)
    off+=512+sz+((-sz)%512); k+=1
