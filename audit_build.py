import json, glob, zipfile, os, struct, sys
sys.path.insert(0, '.')
from prelude_lib import Prelude
import hbc

core = open('core.fixed.js', encoding='utf-8').read()
B = open('code_b.fixed.js', encoding='utf-8').read()
bs = open('tancrypt/bootstrap.fixed.js', encoding='utf-8').read()
ok = True
def chk(cond, label, extra=''):
    global ok
    print(('OK  ' if cond else 'FAIL'), label, extra)
    if not cond: ok = False

# --- core: prior fixes remain ---
chk("if(i.badgesPermanent)return false;" in core, 'core permanent bypass')
chk(core.count("badgesPermanent") >= 4, 'core permanent handlers', str(core.count("badgesPermanent")))
chk("if(e==='badgesPermanent'){const n=!!c;" in core, 'core permanent setter branch')
chk("function Cl(e){tl('cycleTimer');if(!e||e!==Qc.current||!el()||i.badgesPermanent||Il())return;" in core, 'core cycle schedule blocked when permanent')
chk("Qc.current&&!Qc.switching&&el()&&!i.badgesPermanent&&!Il()" in core, 'core tick cycle blocked when permanent')
chk("if(Qc.current){bl().forEach((e,t)=>_l(e,t));if(el()&&!i.badgesPermanent&&!Il()" in core, 'core connection-open cycle blocked when permanent')
chk("if(!e||e.state!=='active'||!De('badges')||!Qc.current)return;if(el()&&!i.badgesPermanent&&!Il()" in core, 'core app-state cycle blocked when permanent')
chk("if(e==='badgesPermanent'){if(t)tl('cycleTimer');if(!$c())Bl();else if(!Qc.current&&t)Pl(300);else if(Qc.current&&!t)Cl(Qc.current)}" in core, 'core permanent toggle clears/resumes cycle')
chk("Qc.extra.push(r);wl(r,n).catch(()=>{})" in core, 'core timer hardening Dl')
chk("Sl(t,i+1).catch(()=>{})" in core, 'core rotation all extras kl')
chk("APP_STATE_UPDATE" in core and "Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4" in core, 'core watchdog + app state')
chk(core.count("Venus") == 0 and core.count("venus") == 0 and core.count("VENUS") == 0, 'core zero venus tokens')
chk(core.count("'TancryptEmoji'") == 1, 'core native TancryptEmoji kept')
for tok in ['tancrypt-compress-v1:', 'tancrypt-diag-v1:', 'tancrypt-emoji-v1:', 'tancrypt-font-v1:', 'tancrypt-i18n-v1:', 'tancrypt-media-v1:', 'tancrypt-monet-v1:', 'tancrypt-voice-v1:', 'tancrypt-patches.json', 'tancrypt-log.txt']:
    chk(tok in core, 'native token ' + tok)
chk('tancrypt-server-' in core and '(?:tancrypt|ven(?:us))-server-' in core, 'server icon legacy fallback')

# --- core: new handoff logout fix ---
chk(core.count('function tancryptDesktopToken(') == 1, 'desktop mint helper present')
chk(core.count('function tancryptDesktopFail(') == 1, 'desktop fail/pause helper present')
chk("delete Qc.analytics[uid]" in core and "Qc.error='paused'" in core, 'pause clears analytics + sets paused')
chk("yc('/auth/handoff',{key},false,'post',undefined,{authorization:mobile})" in core, 'handoff create uses mobile token, no spoof')
chk("Za+'/api/v9/auth/handoff/exchange'" in core, 'handoff exchange endpoint')
chk("credentials:'include',headers:hd" in core, 'exchange carries client cookies')
chk("yc('/science',{token:o,events:n},true,'post',undefined,{authorization:d})" in core, '/science uses desktop token')
chk("yc('/activities'," in core and "{authorization:r});" in core and "const n=await yc('/activities'" in core, '/activities uses desktop token')
chk("yc('/science',{token:o,events:n},true,'post',undefined,{authorization:i})" not in core, 'old mobile-token /science removed')
chk("ll(n);if(!r||!t&&n!==Qc.user)" not in core, 'old mobile-token /activities auth removed')
chk("desktopTokens:{},desktopMint:{},desktopPaused:{}" in core, 'Qc desktop state fields')
chk("if(Qc.error==='paused')return;" in core, 'yl keeps paused status')
chk("if(e==='badges'&&t){Qc.desktopPaused={};Qc.desktopMint={};if(Qc.error)Qc.error='';}" in core, 'toggle resets pause')
chk(core.count('Qc.desktopPaused[') >= 7, 'pause guards wired', str(core.count('Qc.desktopPaused[')))
chk("err.status===401||err.status===403" in core, '401/403 badge failure pauses')
chk("st===400||st===401||st===403||st===404||st===405" in core, 'handoff hard-fail pause set')

# --- core: quest desktop heartbeat logout fix ---
chk(core.count("o=await tancryptDesktopToken(cc.user)}catch(err){const q=new Error('Desktop authorization unavailable')") == 1, 'quest desktop heartbeat mints desktop token')
chk("if(t&&cc.user&&err&&(err.status===401||err.status===403))delete Qc.desktopTokens[cc.user]" in core, 'quest desktop 401 clears cached token')
chk("tancryptDesktopToken(t).then(o=>send({authorization:o}),()=>{})" in core, 'quest terminal heartbeat uses desktop token')
chk("const n=await yc('/applications/public?application_ids='+e,undefined,true,'get',undefined,{authorization:k})" in core, 'quest app lookup uses desktop token')
chk("yc('/quests/'+e.id+'/heartbeat',{terminal:true},n,undefined,()=>cc.user===t).then" not in core, 'old mobile-token terminal heartbeat removed')
chk("const r=await yc('/quests/'+e.id+'/heartbeat',n,t,undefined,()=>{const t=E(e);return!!(t&&!t.userStatus.completedAt)});" not in core, 'old mobile-token quest heartbeat removed')

# --- B: prior fixes + permanent UI ---
chk(B.count('Venus') == 0 and B.count('venus') == 0 and "t.app===ri||t.app==='Ven'+'us Patches'" in B, 'B zero venus tokens, legacy backup tag kept')
chk("badgesGamesAtOnce:2,badgesPermanent:false" in B, 'B permanent default')
chk("key:'badgesPermanent',label:r('Permanent rotation')" not in B, 'B permanent toggle row removed')
chk("value:i.badgesPermanent?0:i.badgesCycleMinutes,disabled:!k," in B, 'B cycle selector shows Permanent as 4th option')
chk("onChange:e=>{if(e===0){if(!i.badges)I('badges',true);if(!i.badgesGameTime&&!i.badgesUniqueGames)I('badgesGameTime',true);I('badgesPermanent',true)}else{if(i.badgesPermanent)I('badgesPermanent',false);I('badgesCycleMinutes',e)}}" in B, 'B cycle option toggles permanent mode and restores minutes')
chk("presets:ft.map(e=>({value:e,label:r('{n} min',{n:e})})).concat([{value:0,label:r('Permanent')}])" in B, 'B cycle presets include Permanent')
chk("hint:i.badgesPermanent?'Plays the same games forever, without switching, until you turn it off.':'Every 15 minutes reaches all 100 games for the top tier in about a day. After that, games stop switching.'" in B, 'B permanent hint')
chk("disabled:!k||i.badgesPermanent," not in B, 'B cycle selector stays editable while permanent')
chk("if(s&&gt()&&i.badgesPermanent)c.push(r('Permanent rotation is on, so these games stay put.'));else if(s&&gt()&&!pt())" in B, 'B permanent status line')
chk('Keeps switching games after all 100' not in B and 'Games keep switching for as long' not in B, 'B old permanent strings gone')
chk('"Permanent"]' in B, 'B search keyword')
chk("if(ht.error==='paused')c.push(r('Paused so Discord" in B, 'B paused status text')
chk("ht.error?B(r('Couldn" in B, 'B grant error line kept')
chk("e.RN.Alert.alert" in B, 'B RN Alert confirm kept')
chk("What's new" not in B, 'B no What\'s new')
chk('CHANGELOG.md' not in B and '/issues/new/choose' not in B, 'B old GitHub issue/changelog links gone')
chk('https://discord.gg/zNmPs6hKN' in B and 'https://github.com/t4ncrypt/DiscordModify' in B, 'B new About links')
chk('App source' in B and 'Report a problem' in B, 'B About labels')
chk('tancrypt on GitHub' not in B, 'B old GitHub source wording gone')

# --- i18n ---
files = sorted(glob.glob('tancrypt/i18n_fixed/*.json'))
chk(len(files) == 29, 'i18n count', str(len(files)))
need = ["Permanent", "Permanent rotation", "Plays the same games forever, without switching, until you turn it off.", "Minutes can't be changed while Permanent rotation is on.", "Permanent rotation is on, so these games stay put.", "Paused so Discord doesn't sign you out. Turn Badges off and on to try again.", "App source", "Open the tancrypt GitHub repository.", "Join the tancrypt Discord server."]
oldneed = ["Keeps switching games after all 100 top-tier games are played, until you turn it off.", "Games keep switching for as long as Permanent rotation is on."]
bad = []
for p in files:
    d = json.load(open(p, encoding='utf-8'))
    s = d['strings']
    qbad = [k for k, v in s.items() if isinstance(v, str) and '?' in v and '?' not in k]
    if len(s) != 1732 or any(k not in s or not s[k] for k in need) or any(k in s for k in oldneed) or qbad:
        bad.append((os.path.basename(p), len(s), len(qbad)))
chk(not bad, 'i18n 1732 keys x29 with all new strings, no old keys, no ? corruption', str(bad[:3]))

# --- bootstrap.fixed.js ---
chk(bs.count('badgesPermanent') >= 1, 'bootstrap settings has badgesPermanent')
chk('badgesPermanent\\":false' in bs or 'badgesPermanent":false' in bs, 'bootstrap default literal')

# --- built fixed APK: decoded bundle matches sources and contains new code ---
apk = zipfile.ZipFile('Discord_351.11 - Stable.fixed.apk')
b = apk.read('assets/index.android.bundle')
inj = json.loads(apk.read('assets/tancrypt/injection.json'))
ob = zipfile.ZipFile('Discord_351.11 - Stable.apk').read('assets/index.android.bundle')
hdr = dict(zip(hbc.HEADER, struct.unpack_from('<20I', ob, 32)))
H = hbc.HBC.__new__(hbc.HBC); H.b = ob; H._s = {}; H.h = hdr
off = 128 + hdr['functionCount'] * 12 + hdr['stringKindCount'] * 4 + hdr['identifierCount'] * 4
H.strTab = off; off += hdr['stringCount'] * 4; H.ovfTab = off; off += hdr['overflowStringCount'] * 8; H.strStore = off
pl = Prelude(b, lambda i: H.string(i), injection=inj)
chk(pl.texts[1] == core, 'bundle core segment == core.fixed.js')
chk(pl.texts[2] == B, 'bundle B segment == code_b.fixed.js')
chk('badgesGamesAtOnce\\":2,\\"badgesPermanent\\":false' in pl.texts[0], 'bundle prelude settings includes badgesPermanent default')
chk(pl.texts[0].count('badgesPermanent') == 1, 'bundle prelude presents single permanent default', str(pl.texts[0].count('badgesPermanent')))
chk(apk.read('assets/tancrypt/bootstrap.js').decode('utf-8') == bs, 'apk bootstrap.js == bootstrap.fixed.js')
chk(all('venus' not in pl.texts[i].lower() for i in range(3)), 'bundle prelude texts zero venus')
chk(pl.texts[0].count('__tancryptPatches') == 2, 'bundle prelude global guard renamed')
chk('tancryptDesktopToken' in pl.texts[1] and "credentials:'include'" in pl.texts[1], 'bundle carries handoff fix')
chk('tancryptDesktopToken(cc.user)' in pl.texts[1] and 'Desktop authorization unavailable' in pl.texts[1], 'bundle carries quest desktop heartbeat fix')
chk("ht.error==='paused'" in pl.texts[2], 'bundle carries paused UI text')
_base_apk = zipfile.ZipFile('Discord_351.11 - Stable.apk')
_old_prefix = next(n[:-len('bootstrap.js')] for n in _base_apk.namelist() if n.startswith('assets/') and n.endswith('/bootstrap.js'))
chk(not any(n.startswith(_old_prefix) for n in apk.namelist()), 'old asset directory gone')
apk_i18n = json.loads(apk.read('assets/tancrypt/i18n/id.json').decode('utf-8'))
chk(apk_i18n['strings'].get("Paused so Discord doesn't sign you out. Turn Badges off and on to try again.") == 'Dijeda agar Discord tidak mengeluarkanmu. Matikan lalu nyalakan lagi Lencana untuk mencoba lagi.', 'apk id.json has paused translation')
chk(apk_i18n['strings'].get("Minutes can't be changed while Permanent rotation is on.") == 'Menit tidak bisa diubah selama Rotasi permanen aktif.', 'apk id.json has new perma hint')
chk(apk_i18n['strings'].get('Plays the same games forever, without switching, until you turn it off.') == 'Memainkan game yang sama selamanya, tanpa berganti, sampai kamu mematikannya.', 'apk id.json has new perma subtitle')
chk(apk_i18n['strings'].get('Permanent') == 'Permanen', 'apk id.json has Permanent option translation')
print('\nRESULT:', 'ALL PASS' if ok else 'FAILURES PRESENT')
sys.exit(0 if ok else 1)
