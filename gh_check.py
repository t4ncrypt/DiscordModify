import urllib.request, hashlib

url = 'https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord.apk'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPRedirectHandler())
h = hashlib.sha256(); n = 0
req = urllib.request.Request(url, headers={'User-Agent': 'tancrypt-check'})
with opener.open(req, timeout=180) as r:
    print('FINAL_URL', r.geturl())
    print('STATUS', r.status, 'len', r.headers.get('Content-Length'))
    while True:
        b = r.read(1 << 20)
        if not b: break
        h.update(b); n += len(b)
print('GITHUB HASH', n, h.hexdigest())
