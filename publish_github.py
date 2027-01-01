import os, sys, json, subprocess, urllib.request, urllib.error

# Usage: python publish_github.py <tag> [notes]
# Requires GITHUB_TOKEN (fine-grained PAT with Contents: Read and write on t4ncrypt/DiscordModify).
REPO = 't4ncrypt/DiscordModify'
APK = os.path.join('dist', 'discord.apk')

token = os.environ.get('GITHUB_TOKEN', '')
if not token:
    print('NO GITHUB_TOKEN'); sys.exit(1)
if not os.path.isfile(APK):
    print('missing', APK); sys.exit(1)

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def api(method, path, body=None):
    req = urllib.request.Request('https://api.github.com' + path, method=method)
    req.add_header('Authorization', 'Bearer ' + token)
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('X-GitHub-Api-Version', '2022-11-28')
    req.add_header('User-Agent', 'tancrypt-publish')
    data = None
    if body is not None:
        data = json.dumps(body).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    try:
        with opener.open(req, data=data, timeout=60) as r:
            raw = r.read().decode('utf-8')
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8', 'replace')
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw

tag = sys.argv[1]
notes = sys.argv[2] if len(sys.argv) > 2 else ('tancrypt Discord APK ' + tag)

st, rel = api('GET', '/repos/' + REPO + '/releases/tags/' + tag)
if st == 404:
    st, rel = api('POST', '/repos/' + REPO + '/releases', {
        'tag_name': tag, 'name': tag, 'body': notes, 'draft': True, 'prerelease': False,
    })
if st not in (200, 201):
    print('release failed', st, rel); sys.exit(1)
rid = rel['id']
print('release', rel['html_url'], 'id', rid)

# Drop any previous upload with the same asset name (re-runs).
st, assets = api('GET', '/repos/' + REPO + '/releases/%d/assets' % rid)
if st == 200:
    for a in assets:
        if a['name'] == 'discord.apk':
            api('DELETE', '/repos/' + REPO + '/releases/assets/%d' % a['id'])
            print('deleted old asset', a['id'])

upload_url = 'https://uploads.github.com/repos/%s/releases/%d/assets?name=discord.apk' % (REPO, rid)
cmd = [
    'curl.exe', '--noproxy', '*', '-sS', '-L', '--http1.1', '--retry', '5', '--retry-all-errors', '--retry-delay', '5',
    '--max-time', '900', '-X', 'POST',
    '-H', 'Authorization: Bearer ' + token,
    '-H', 'Accept: application/vnd.github+json',
    '-H', 'X-GitHub-Api-Version: 2022-11-28',
    '-H', 'Content-Type: application/vnd.android.package-archive',
    '-H', 'Expect:',
    '--data-binary', '@' + APK,
    upload_url, '-o', 'gh_asset_result.json', '-w', 'HTTP:%{http_code} UP:%{size_upload}\n',
]
r = subprocess.run(cmd)
try:
    d = json.load(open('gh_asset_result.json', encoding='utf-8-sig'))
    print('asset', d.get('name'), d.get('size'), d.get('state'), d.get('digest'))
    print('url', d.get('browser_download_url'))
except Exception as e:
    print('upload response unreadable', e); sys.exit(1)
if d.get('state') != 'uploaded':
    print('upload incomplete; leaving release as draft'); sys.exit(1)
# Publish only after the asset is fully uploaded, so /releases/latest never points at a missing asset.
st, rel = api('PATCH', '/repos/' + REPO + '/releases/%d' % rid, {'draft': False})
if st != 200:
    print('publish failed', st, rel); sys.exit(1)
print('published', rel.get('html_url'))
print('latest:', 'https://github.com/%s/releases/latest/download/discord.apk' % REPO)
