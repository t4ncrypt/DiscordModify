import urllib.request, hashlib
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ["http://192.168.1.17/discord.apk?v=20","http://192.168.1.17/tancrypt.apk?v=20","http://192.168.1.17:8088/discord.apk?v=20"]:
    h=hashlib.sha256(); n=0
    with opener.open(u, timeout=180) as r:
        print(u, r.status, 'len', r.headers.get('Content-Length'), 'lm', r.headers.get('Last-Modified'))
        while True:
            b=r.read(1<<20)
            if not b: break
            h.update(b); n+=len(b)
    print('HASH', u, n, h.hexdigest())
