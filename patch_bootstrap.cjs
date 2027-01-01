const fs = require('fs');
const src = fs.readFileSync('tancrypt/bootstrap.js', 'utf8');
const marker = '(0,eval)(';
const m = src.indexOf(marker);
if (m < 0) throw new Error('eval marker not found');
const start = m + marker.length;
if (src[start] !== '"') throw new Error('expected string literal after eval, got ' + src[start]);
// scan JS double-quoted string literal
let i = start + 1;
for (; i < src.length; i++) {
  const ch = src[i];
  if (ch === '\\') { i++; continue; }
  if (ch === '"') break;
}
if (i >= src.length) throw new Error('unterminated string literal');
const lit = src.slice(start, i + 1);
const core = eval(lit);
const diskCore = fs.readFileSync('core.js', 'utf8');
console.log('core len', core.length, 'disk core len', diskCore.length, 'same', core === diskCore);

let patched = core;

// Keep the upstream per-request desktop spoof intact: questRequest() swaps to the desktop
// identity only on the Play/Activity/badge requests and strips the phone X-Installation-ID and
// X-Fingerprint. Global desktop headers on every request make Discord invalidate the session
// (logout loop), so no global override is applied here.

// The base runtime chunks (tancrypt/bootstrap.js, core.js, CODE_B.js) are already rebranded:
// old brand tokens map to tancrypt/Tancrypt/TANCRYPT_ in the same way the dex was renamed,
// so patches below work directly on the tancrypt baseline.
const countOf = (text, needle) => text.split(needle).length - 1;
const expectCount = (text, needle, n) => {
  const c = countOf(text, needle);
  if (c !== n) throw new Error('anchor count ' + JSON.stringify(needle) + ' = ' + c + ', expected ' + n);
};
const replaceOnce = (text, oldStr, newStr) => {
  expectCount(text, oldStr, 1);
  return text.split(oldStr).join(newStr);
};

// Quest desktop-identity fix (same client-identity binding as Auto Badge):
// Play/Activity quest heartbeats and application lookups spoof desktop UA/X-Super-Properties.
// Sending them with the mobile session token makes Discord revoke the token and log out
// (HTTP 401 on POST /quests/{id}/heartbeat). Route those desktop-spoofed requests through a
// desktop-bound token minted via Authentication Handoff; mobile video quests and mobile
// activity quests stay on the phone session with no desktop headers at all.
patched = replaceOnce(
  patched,
  "async function I(e,t){const n={application_id:e.task.applicationId,terminal:false};if(e.executablePath)n.executable_path=e.executablePath;const r=await yc('/quests/'+e.id+'/heartbeat',n,t,undefined,()=>{const t=E(e);return!!(t&&!t.userStatus.completedAt)});if(!d(e))return{value:0,completed:false};",
  "async function I(e,t){const n={application_id:e.task.applicationId,terminal:false};if(e.executablePath)n.executable_path=e.executablePath;let h;if(t){if(!cc.user)throw new Error('Not signed in');let o;try{o=await tancryptDesktopToken(cc.user)}catch(err){const q=new Error('Desktop authorization unavailable');q.status=err&&err.status||0;q.desktopBlocked=true;throw q}h={authorization:o}}let r;try{r=await yc('/quests/'+e.id+'/heartbeat',n,t,undefined,()=>{const t=E(e);return!!(t&&!t.userStatus.completedAt)},h)}catch(err){if(t&&cc.user&&err&&(err.status===401||err.status===403))delete Qc.desktopTokens[cc.user];throw err}if(!d(e))return{value:0,completed:false};"
);

patched = replaceOnce(
  patched,
  "function vc(e){if(!e||e.beating===undefined||e.terminated||e.generation!==cc.generation)return;e.terminated=true;const t=cc.user,n=e.beating;try{const t=uc(),n=t&&t.getQuest(e.id);if(!n||!n.userStatus||!n.userStatus.enrolledAt||n.userStatus.completedAt||!(Dc(n.config&&n.config.expiresAt)>Date.now()))return}catch(e){return}yc('/quests/'+e.id+'/heartbeat',{terminal:true},n,undefined,()=>cc.user===t).then(n=>{const r=cc.user===t?Nc(n&&n.body):null;if(r)Oc({type:'QUESTS_SEND_HEARTBEAT_SUCCESS',questId:e.id,userStatus:r})},()=>{})}",
  "function vc(e){if(!e||e.beating===undefined||e.terminated||e.generation!==cc.generation)return;e.terminated=true;const t=cc.user,n=e.beating;try{const t=uc(),n=t&&t.getQuest(e.id);if(!n||!n.userStatus||!n.userStatus.enrolledAt||n.userStatus.completedAt||!(Dc(n.config&&n.config.expiresAt)>Date.now()))return}catch(e){return}const send=h=>yc('/quests/'+e.id+'/heartbeat',{terminal:true},n,undefined,()=>cc.user===t,h).then(n=>{const r=cc.user===t?Nc(n&&n.body):null;if(r)Oc({type:'QUESTS_SEND_HEARTBEAT_SUCCESS',questId:e.id,userStatus:r})},err=>{if(n&&t&&err&&(err.status===401||err.status===403))delete Qc.desktopTokens[t]});if(n){if(!t)return;tancryptDesktopToken(t).then(o=>send({authorization:o}),()=>{});return}send()}"
);

patched = replaceOnce(
  patched,
  "const n=await yc('/applications/public?application_ids='+e,undefined,true,'get');const r=n&&n.body,",
  "if(!cc.user)return null;let k;try{k=await tancryptDesktopToken(cc.user)}catch(err){return null}const n=await yc('/applications/public?application_ids='+e,undefined,true,'get',undefined,{authorization:k});const r=n&&n.body,"
);

// Auto Badge permanent mode: when badgesPermanent is on, the 1-3 active games stay
// running forever (no timed switching), the minutes setting is locked, and turning it
// off resumes normal rotation.
const oldIl = "function Il(){const e=tu('GAME_VARIETY');return Qc.played.size>=zc||!!(e&&e.current!=null&&e.current>=zc)}";
const newIl = "function Il(){if(i.badgesPermanent)return false;const e=tu('GAME_VARIETY');return Qc.played.size>=zc||!!(e&&e.current!=null&&e.current>=zc)}";
patched = replaceOnce(patched, oldIl, newIl);

patched = replaceOnce(
  patched,
  "if(e==='badgesCycleMinutes')return Q(t);if(e==='badgesGamesAtOnce')return Z(t);",
  "if(e==='badgesCycleMinutes')return Q(t);if(e==='badgesGamesAtOnce')return Z(t);if(e==='badgesPermanent')return!!t;"
);

patched = replaceOnce(
  patched,
  "if(e==='badgesCycleMinutes'&&Qc.current)Cl(Qc.current);Zh();Se('badges')}",
  "if(e==='badgesCycleMinutes'&&Qc.current)Cl(Qc.current);if(e==='badgesPermanent'){if(t)tl('cycleTimer');if(!$c())Bl();else if(!Qc.current&&t)Pl(300);else if(Qc.current&&!t)Cl(Qc.current)}Zh();Se('badges')}"
);

// Auto Badge logout fix (Discord client-identity binding, Dec 2026):
// /science and /activities used to send desktop-spoofed headers with the mobile session token,
// which makes Discord revoke the token and log the user out. Mint a separate desktop-bound token
// via Authentication Handoff (POST /auth/handoff from the mobile session, then unauthenticated
// POST /auth/handoff/exchange from a normal desktop client identity) and use it only as the
// Authorization header of those two desktop-spoofed requests. If handoff is refused, pause Auto
// Badge for that account instead of ever sending a desktop-spoofed request with the mobile token.
patched = replaceOnce(
  patched,
  ",switching:false,switchTimer:undefined};",
  ",switching:false,switchTimer:undefined,desktopTokens:{},desktopMint:{},desktopPaused:{}};"
);

const desktopHelpers = `
function tancryptDesktopHeaders(){const t=Rc();const n=cc.desktop&&cc.desktop.locale||'en-US';return {'User-Agent':$a,'X-Super-Properties':t,'sec-ch-ua-platform':'"Windows"','sec-ch-ua':Ja.brands,'sec-ch-ua-mobile':'?0','Accept':'*/*','Origin':Za,'Sec-Fetch-Site':'same-origin','Sec-Fetch-Mode':'cors','Sec-Fetch-Dest':'empty','Referer':Qa,'Accept-Language':n}}
function tancryptDesktopFail(uid,err){const st=err&&err.status;delete Qc.desktopTokens[uid];delete Qc.desktopMint[uid];const hard=st===400||st===401||st===403||st===404||st===405;if(!hard)return;try{delete Qc.analytics[uid]}catch(_){}if(Qc.desktopPaused[uid]){Qc.error='paused';Se('badges');return}Qc.desktopPaused[uid]=true;Qc.error='paused';try{Bl()}catch(_){}Qc.error='paused';Se('badges')}
function tancryptDesktopToken(uid){const cached=Qc.desktopTokens[uid];if(cached)return Promise.resolve(cached);const inflight=Qc.desktopMint[uid];if(inflight)return inflight;const p=(async()=>{const mobile=ll(uid);if(!mobile){const r=new Error('Not signed in to this account');r.status=0;throw r}if(typeof e.fetch!=='function'){const r=new Error('handoff unsupported');r.status=400;throw r}const key=Ic();const h=await yc('/auth/handoff',{key},false,'post',undefined,{authorization:mobile});const ht=h&&h.body&&h.body.handoff_token;if(typeof ht!=='string'||!ht){const r=new Error('handoff unavailable');r.status=400;throw r}const hd=Object.assign(tancryptDesktopHeaders(),{'Content-Type':'application/json'});try{const login=Promise.resolve().then(()=>e.fetch(Za+'/login',{method:'GET',credentials:'include',headers:Object.assign({},hd,{'Sec-Fetch-Mode':'navigate','Sec-Fetch-Dest':'document',Accept:'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'})}));await Promise.race([login.then(()=>1,()=>0),new Promise(r=>Vu(()=>r(0),4e3,false))])}catch(_){}const rs=await e.fetch(Za+'/api/v9/auth/handoff/exchange',{method:'POST',credentials:'include',headers:hd,body:JSON.stringify({key,handoff_token:ht})});let j=null;try{j=await rs.json()}catch(_){}if(!rs.ok||!j||typeof j.token!=='string'||!j.token||j.user&&j.user.id&&j.user.id!==uid){const r=new Error('handoff exchange failed');r.status=rs.ok?400:rs.status||400;throw r}Qc.desktopTokens[uid]=j.token;return j.token})();Qc.desktopMint[uid]=p;return p.then(t=>{if(Qc.desktopMint[uid]===p)delete Qc.desktopMint[uid];return t},err=>{if(Qc.desktopMint[uid]===p)delete Qc.desktopMint[uid];throw err})}
`;
patched = replaceOnce(patched, "function $c(){", desktopHelpers + "function $c(){");

// Re-enabling Badges resets a handoff pause so the user can retry.
patched = replaceOnce(
  patched,
  "function f(e,t){if(e==='badges')c(t);",
  "function f(e,t){if(e==='badges')c(t);if(e==='badges'&&t){Qc.desktopPaused={};Qc.desktopMint={};if(Qc.error)Qc.error='';}"
);

// Keep the paused status instead of letting a late error overwrite it.
patched = replaceOnce(
  patched,
  "function yl(e){const t=e&&e.status;Qc.error=t||'offline';Se('badges')}",
  "function yl(e){if(Qc.error==='paused')return;const t=e&&e.status;Qc.error=t||'offline';Se('badges')}"
);

// /science: analytics token lookup stays on the mobile session; the spoofed POST uses the desktop token.
patched = replaceOnce(
  patched,
  "const o=await t(r,i);await yc('/science',{token:o,events:n},true,'post',undefined,{authorization:i})",
  "const o=await t(r,i);if(Qc.desktopPaused[r]){const e=new Error('paused');e.status=0;throw e}let d;try{d=await tancryptDesktopToken(r)}catch(err){tancryptDesktopFail(r,err);throw err}try{await yc('/science',{token:o,events:n},true,'post',undefined,{authorization:d})}catch(err){if(err&&(err.status===401||err.status===403))tancryptDesktopFail(r,err);throw err}"
);

// /activities: same split; the mobile token is only used to mint the desktop token.
patched = replaceOnce(
  patched,
  "async function Al(e,t){const n=e.user,r=ll(n);if(!r||!t&&n!==Qc.user)return false;",
  "async function Al(e,t){const n=e.user;if(!ll(n)||!t&&n!==Qc.user||Qc.desktopPaused[n])return false;let r;try{r=await tancryptDesktopToken(n)}catch(err){tancryptDesktopFail(n,err);return false}"
);
patched = replaceOnce(
  patched,
  "{authorization:r});const i=n&&n.body&&n.body.token;if(typeof i==='string'&&i)e.token=i;Qc.secondsSession+=s;return true}catch(t){e.token=null;return false}}",
  "{authorization:r});const i=n&&n.body&&n.body.token;if(typeof i==='string'&&i)e.token=i;Qc.secondsSession+=s;return true}catch(t){e.token=null;if(t&&(t.status===401||t.status===403))tancryptDesktopFail(n,t);return false}}"
);

// Paused accounts must not restart timers or start a new cycle until re-enabled.
patched = replaceOnce(
  patched,
  "function Pl(e){tl('startTimer');if(!De('badges'))return;",
  "function Pl(e){tl('startTimer');if(!De('badges'))return;if(Qc.desktopPaused[Qc.user||wf()])return;"
);
patched = replaceOnce(
  patched,
  "if(Qc.switching)return;if(!Qc.user)cl(wf()||null);if(!De('badges')||!Qc.user)return;Ul(false);",
  "if(Qc.switching)return;if(!Qc.user)cl(wf()||null);if(!De('badges')||!Qc.user||Qc.desktopPaused[Qc.user])return;Ul(false);"
);
patched = replaceOnce(
  patched,
  "function Rl(){if(!bl().length||Qc.heartbeatTimer!==undefined)return;",
  "function Rl(){const da=bl();if(!da.length||Qc.heartbeatTimer!==undefined||Qc.desktopPaused[da[0].user])return;"
);

// Auto Badge timer hardening:
// - cycle timer/heartbeat start immediately, without waiting on /science network calls
// - final heartbeats/activity closes fire in the background so a stalled request cannot stop rotation
// - rotate all active games (including "Games at once" extras) on each cycle
// - watchdog tick + CONNECTION_OPEN + APP_STATE_UPDATE recover an overdue/lost timer
const oldDl = "async function Dl(e){const t=$c()&&Qc.current?El()-1:0;while(Qc.extra.length>t){const e=Qc.extra.length,t=Qc.extra.pop();Sl(t,e)}while(Qc.extra.length<t&&Qc.current){const t=new Set(bl().map(e=>e.game.id)),n=Qc.extra.length+1;const r=Tl(sl(e,t));Qc.extra.push(r);await wl(r,n)}}";
const newDl = "async function Dl(e){const t=$c()&&Qc.current?El()-1:0;while(Qc.extra.length>t){const e=Qc.extra.length,t=Qc.extra.pop();Sl(t,e).catch(()=>{})}while(Qc.extra.length<t&&Qc.current){const t=new Set(bl().map(e=>e.game.id)),n=Qc.extra.length+1;const r=Tl(sl(e,t));Qc.extra.push(r);wl(r,n).catch(()=>{})}}";
patched = replaceOnce(patched, oldDl, newDl);

const oldKl = "async function kl(){const e=Qc.current;Qc.current=null;tl('cycleTimer');if(e){await Sl(e,0);Qc.cycled++}if($c()&&Qc.user)await vl(e?e.game.id:null);else{Zh();Se('badges')}}";
const newKl = "async function kl(){const e=Qc.current,x=Qc.extra.slice();if(!e&&!x.length)return;Qc.current=null;Qc.extra=[];tl('cycleTimer');const s=[];if(e){Qc.cycled++;s.push(e.game.id);Sl(e,0).catch(()=>{})}x.forEach((t,i)=>{s.push(t.game.id);Sl(t,i+1).catch(()=>{})});if($c()&&Qc.user)await vl(s);else{Zh();Se('badges')}}";
patched = replaceOnce(patched, oldKl, newKl);

const oldVl = "function e(){tl('tickTimer');if(!Qc.current)return;Qc.tickTimer=Vu(()=>{Qc.tickTimer=undefined;Se('badges');e()},3e4,false)}return async function(t){const n=++Qc.generation;Qc.extra.forEach(e=>{e.generation=n});if(!$c()||!Qc.user)return;const r=await rl();if(n!==Qc.generation||!$c()||!Qc.user||Qc.current)return;const i=new Set(Qc.extra.map(e=>e.game.id));if(t)i.add(t);const o=Tl(sl(r,i));Qc.current=o;Qc.last=o.game;Zh();Se('badges');await wl(o,0);if(o!==Qc.current)return;await Dl(r);Rl();Cl(o);e();Se('badges')}}";
const newVl = "function e(){tl('tickTimer');if(!Qc.current)return;Qc.tickTimer=Vu(()=>{Qc.tickTimer=undefined;if(Qc.current&&!Qc.switching&&el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();Se('badges');e()},3e4,false)}return async function(t){const n=++Qc.generation;Qc.extra.forEach(e=>{e.generation=n});if(!$c()||!Qc.user||Qc.desktopPaused[Qc.user])return;let r;try{r=await Promise.race([rl(),new Promise(x=>Vu(()=>x(Qc.catalog||Zc),8e3,false))])}catch(_){r=Qc.catalog||Zc}if(n!==Qc.generation||!$c()||!Qc.user||Qc.current)return;const i=new Set();if(Array.isArray(t))t.forEach(e=>i.add(e));else if(t)i.add(t);const o=Tl(sl(r,i));Qc.current=o;Qc.last=o.game;Zh();Rl();Cl(o);e();Se('badges');wl(o,0).catch(()=>{});Dl(r).catch(()=>{})}}";
patched = replaceOnce(patched, oldVl, newVl);

const oldConn = "function t(t){const n=t&&t.user&&t.user.id||wf();e();if(n&&Qc.user&&n!==Qc.user){Bl();Qc.cycled=0;Qc.secondsSession=0}if(n)cl(n);$l();if(!De('badges'))return;if(Qc.current)bl().forEach((e,t)=>_l(e,t));else Pl(6e3)}";
const newConn = "function t(t){const n=t&&t.user&&t.user.id||wf();e();if(n&&Qc.user&&n!==Qc.user){Bl();Qc.cycled=0;Qc.secondsSession=0}if(n)cl(n);$l();if(!De('badges'))return;if(Qc.desktopPaused[Qc.user])return;if(Qc.current){bl().forEach((e,t)=>_l(e,t));if(el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)}else Pl(6e3)}";
patched = replaceOnce(patched, oldConn, newConn);

const oldSub = "n.subscribe('CONNECTION_OPEN',t);n.subscribe('LOGOUT',()=>{Bl();cl(null)});n.subscribe('MULTI_ACCOUNT_SWITCH_START',()=>{Bl();Qc.switching=true;tl('switchTimer');Qc.switchTimer=Vu(e,6e4,false)});n.subscribe('UPDATE_CONSENTS',()=>{if(De('badges'))Se('badges')})";
const newSub = "n.subscribe('CONNECTION_OPEN',t);n.subscribe('LOGOUT',()=>{Bl();cl(null)});n.subscribe('MULTI_ACCOUNT_SWITCH_START',()=>{Bl();Qc.switching=true;tl('switchTimer');Qc.switchTimer=Vu(e,6e4,false)});n.subscribe('UPDATE_CONSENTS',()=>{if(De('badges'))Se('badges')});n.subscribe('APP_STATE_UPDATE',e=>{if(!e||e.state!=='active'||!De('badges')||!Qc.current)return;if(el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)})";
patched = replaceOnce(patched, oldSub, newSub);

// Permanent rotation: explicit setter branch (toggle must persist), freeze timed switching,
// and block every cycle path while it is on. Turned off -> schedule normal cycling again.
patched = replaceOnce(
  patched,
  "if(e==='badgesGamesAtOnce'){const n=Z(c);if(n===i.badgesGamesAtOnce&&o.storage!=='loading'&&o.storage!=='waiting')return true;i.badgesGamesAtOnce=n;g.add(e);xe();if(t.badges)f(e,n);Se(e);return true}",
  "if(e==='badgesGamesAtOnce'){const n=Z(c);if(n===i.badgesGamesAtOnce&&o.storage!=='loading'&&o.storage!=='waiting')return true;i.badgesGamesAtOnce=n;g.add(e);xe();if(t.badges)f(e,n);Se(e);return true}if(e==='badgesPermanent'){const n=!!c;if(n===i.badgesPermanent&&o.storage!=='loading'&&o.storage!=='waiting')return true;i.badgesPermanent=n;g.add(e);xe();if(t.badges)f(e,n);Se(e);return true}"
);
patched = replaceOnce(
  patched,
  "function Cl(e){tl('cycleTimer');if(!e||e!==Qc.current||!el()||Il())return;",
  "function Cl(e){tl('cycleTimer');if(!e||e!==Qc.current||!el()||i.badgesPermanent||Il())return;"
);
patched = replaceOnce(
  patched,
  "if(Qc.current&&!Qc.switching&&el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();",
  "if(Qc.current&&!Qc.switching&&el()&&!i.badgesPermanent&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();"
);
patched = replaceOnce(
  patched,
  "if(Qc.current){bl().forEach((e,t)=>_l(e,t));if(el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)}",
  "if(Qc.current){bl().forEach((e,t)=>_l(e,t));if(el()&&!i.badgesPermanent&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)}"
);
patched = replaceOnce(
  patched,
  "if(!e||e.state!=='active'||!De('badges')||!Qc.current)return;if(el()&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)",
  "if(!e||e.state!=='active'||!De('badges')||!Qc.current)return;if(el()&&!i.badgesPermanent&&!Il()&&Date.now()-Qc.current.startedAt>=Q(i.badgesCycleMinutes)*6e4)kl();else Cl(Qc.current)"
);

// Upstream repo URL is already pointed at t4ncrypt/DiscordModify in core.js.
for (const tok of ['https://github.com/t4ncrypt/DiscordModify', 'tancrypt-compress-v1:', 'tancrypt-diag-v1:', 'tancrypt-emoji-v1:', 'tancrypt-font-v1:', 'tancrypt-i18n-v1:', 'tancrypt-media-v1:', 'tancrypt-monet-v1:', 'tancrypt-voice-v1:', 'tancrypt-patches.json', 'tancrypt-log.txt', 'TancryptEmoji']) {
  if (countOf(patched, tok) < 1) throw new Error('baseline token missing in A: ' + tok);
}

// Legacy storage compatibility for JS-owned files now written under the tancrypt-* names.
patched = replaceOnce(
  patched,
  "Promise.resolve().then(()=>I.fileExists(r)).then(e=>e?I.readFile(r,'utf8'):null).then(e=>{s=true;const t=Ar.getCurrentUser();",
  "Promise.resolve().then(()=>I.fileExists(r)).then(e=>e?I.readFile(r,'utf8'):Promise.resolve().then(()=>I.fileExists(r.replace(/[^/]*$/,'ven'+'us-deleted-messages.json'))).then(e=>e?I.readFile(r.replace(/[^/]*$/,'ven'+'us-deleted-messages.json'),'utf8'):null)).then(e=>{s=true;const t=Ar.getCurrentUser();"
);
patched = replaceOnce(
  patched,
  "Promise.resolve().then(()=>I.fileExists(n)).then(e=>e?I.readFile(n,'utf8'):null).then(e=>{if(e&&e.length<=mb){",
  "Promise.resolve().then(()=>I.fileExists(n)).then(e=>e?I.readFile(n,'utf8'):Promise.resolve().then(()=>I.fileExists(n.replace(/[^/]*$/,'ven'+'us-themes.json'))).then(e=>e?I.readFile(n.replace(/[^/]*$/,'ven'+'us-themes.json'),'utf8'):null)).then(e=>{if(e&&e.length<=mb){"
);
patched = replaceOnce(
  patched,
  "Promise.resolve().then(()=>I.fileExists(n)).then(e=>e?I.readFile(n,'utf8'):null).then(e=>{if(e&&e.length<=sI){",
  "Promise.resolve().then(()=>I.fileExists(n)).then(e=>e?I.readFile(n,'utf8'):Promise.resolve().then(()=>I.fileExists(n.replace(/[^/]*$/,'ven'+'us-iconpacks.json'))).then(e=>e?I.readFile(n.replace(/[^/]*$/,'ven'+'us-iconpacks.json'),'utf8'):null)).then(e=>{if(e&&e.length<=sI){"
);
patched = replaceOnce(
  patched,
  "Promise.resolve().then(()=>I.fileExists(r)).then(e=>e?I.readFile(r,'utf8'):null).then(e=>{if(!e||e.length>i_",
  "Promise.resolve().then(()=>I.fileExists(r)).then(e=>e?I.readFile(r,'utf8'):Promise.resolve().then(()=>I.fileExists(r.replace(/[^/]*$/,'ven'+'us-translations.json'))).then(e=>e?I.readFile(r.replace(/[^/]*$/,'ven'+'us-translations.json'),'utf8'):null)).then(e=>{if(!e||e.length>i_"
);
patched = replaceOnce(
  patched,
  "Promise.resolve().then(()=>I.fileExists(i)).then(e=>e?I.readFile(i,'utf8'):null).then(r=>{",
  "Promise.resolve().then(()=>I.fileExists(i)).then(e=>e?I.readFile(i,'utf8'):Promise.resolve().then(()=>I.fileExists(i.replace(/[^/]*$/,'ven'+'us-log-'+t.name+'-'+t.account+'.json'))).then(e=>e?I.readFile(i.replace(/[^/]*$/,'ven'+'us-log-'+t.name+'-'+t.account+'.json'),'utf8'):null)).then(r=>{"
);
// Old server-icon files saved before the rename still load.
patched = replaceOnce(
  patched,
  "/^file:\\/\\/\\/\\S*\\/tancrypt-server-\\d{17,20}-\\d+\\.(png|jpe?g|webp|gif)$/i",
  "/^file:\\/\\/\\/\\S*\\/(?:tancrypt|ven(?:us))-server-\\d{17,20}-\\d+\\.(png|jpe?g|webp|gif)$/i"
);

// Decode B literal (second argument to the runtime call, right after the A eval call).
const callMark = ')(global,features,revision,DISCORD_VERSION,settings,status,targetModules,';
const cm = src.indexOf(callMark, i + 1);
if (cm < 0) throw new Error('runtime call mark not found');
let q = cm + callMark.length;
if (src[q] !== '"') throw new Error('expected B string literal at ' + q + ', got ' + src[q]);
let j = q + 1;
for (; j < src.length; j++) {
  const ch = src[j];
  if (ch === '\\') { j++; continue; }
  if (ch === '"') break;
}
if (j >= src.length) throw new Error('unterminated B literal');
const bLit = src.slice(q, j + 1);
const b = eval(bLit);
const diskB = fs.readFileSync('CODE_B.js', 'utf8');
console.log('B len', b.length, 'disk B same', b === diskB);

let patchedB = b;
// Auto Badge permanent mode: default setting, search keywords, panel switch, and accurate cycle hint.
patchedB = replaceOnce(
  patchedB,
  'badgesGamesAtOnce:2,systemFont:false',
  'badgesGamesAtOnce:2,badgesPermanent:false,systemFont:false'
);
patchedB = replaceOnce(
  patchedB,
  '"badges":["Game time","Unique games","Switch games every","Games at once","Add hours now","Advanced","Hours Played","Unique Games Played","Years Active","Personalization"]',
  '"badges":["Game time","Unique games","Switch games every","Games at once","Add hours now","Advanced","Hours Played","Unique Games Played","Years Active","Personalization","Permanent"]'
);
// Permanent is the 4th option in "Switch games every" (after 10 / 15 / 30 min).
// Value 0 is the UI sentinel and maps to the internal badgesPermanent flag.
patchedB = replaceOnce(
  patchedB,
  "i.badgesUniqueGames?n(er,{key:'cycle',title:'Switch games every',value:i.badgesCycleMinutes,disabled:!k,min:ut,max:dt,placeholder:15,inputLabel:r('Minutes, {min} to {max}',{min:ut,max:dt}),format:e=>r('{n} min',{n:e}),onChange:e=>I('badgesCycleMinutes',e),presets:ft.map(e=>({value:e,label:r('{n} min',{n:e})})),hint:'Every 15 minutes reaches all 100 games for the top tier in about a day. After that, games stop switching.'}):null",
  "i.badgesUniqueGames?n(er,{key:'cycle',title:'Switch games every',value:i.badgesPermanent?0:i.badgesCycleMinutes,disabled:!k,min:ut,max:dt,placeholder:15,inputLabel:r('Minutes, {min} to {max}',{min:ut,max:dt}),format:e=>r('{n} min',{n:e}),onChange:e=>{if(e===0){if(!i.badges)I('badges',true);if(!i.badgesGameTime&&!i.badgesUniqueGames)I('badgesGameTime',true);I('badgesPermanent',true)}else{if(i.badgesPermanent)I('badgesPermanent',false);I('badgesCycleMinutes',e)}},presets:ft.map(e=>({value:e,label:r('{n} min',{n:e})})).concat([{value:0,label:r('Permanent')}]),hint:i.badgesPermanent?'Plays the same games forever, without switching, until you turn it off.':'Every 15 minutes reaches all 100 games for the top tier in about a day. After that, games stop switching.'}):null"
);
patchedB = replaceOnce(
  patchedB,
  "if(s&&gt()&&!pt()){const e=Math.max(1,Math.ceil((Gt(i.badgesCycleMinutes)*6e4-(Date.now()-s.startedAt))/6e4));c.push(V(e,'Next game in about {n} minute.','Next game in about {n} minutes.'))}else if(s&&gt())c.push(r('All 100 games for the top tier are played, so games stay put now.'));",
  "if(s&&gt()&&i.badgesPermanent)c.push(r('Permanent rotation is on, so these games stay put.'));else if(s&&gt()&&!pt()){const e=Math.max(1,Math.ceil((Gt(i.badgesCycleMinutes)*6e4-(Date.now()-s.startedAt))/6e4));c.push(V(e,'Next game in about {n} minute.','Next game in about {n} minutes.'))}else if(s&&gt())c.push(r('All 100 games for the top tier are played, so games stay put now.'));"
);
// Backups made before the rename still restore: accept both old and new app tags.
expectCount(patchedB, 't.app===ri&&t.settings', 1);
patchedB = patchedB.replace('t.app===ri&&t.settings', "(t.app===ri||t.app==='Ven'+'us Patches')&&t.settings");
// Old exported account files used the pre-rename kind string; accept both kinds on import.
patchedB = replaceOnce(
  patchedB,
  "if(!n||n.kind!==Ia||typeof n.format!=='number'||n.format>xa||!Array.isArray(n.accounts))",
  "if(!n||n.kind!==Ia&&n.kind!=='ven'+'us-accounts'||typeof n.format!=='number'||n.format>xa||!Array.isArray(n.accounts))"
);
// About -> Links: remove What's new, point App source at the MediaFire APK, and Report a problem at the Discord server.
const oldAbout = "y('TANCRYPT_LINK_CHANGES','What\\'s new','Changes in each release.',N+'/blob/main/CHANGELOG.md',11733,'SparklesIcon');y('TANCRYPT_LINK_ISSUES','Report a problem','Opens a new issue on GitHub.',N+'/issues/new/choose',12113,'BugIcon');y('TANCRYPT_LINK_SOURCE','Source code','tancrypt on GitHub. Free and open source (GPL-3.0).',N,7972,'LinkExternalSmallIcon');";
expectCount(patchedB, oldAbout, 1);
const newAbout = "y('TANCRYPT_LINK_ISSUES','Report a problem','Join the tancrypt Discord server.','https://discord.gg/zNmPs6hKN',12113,'BugIcon');y('TANCRYPT_LINK_SOURCE','App source','Open the tancrypt GitHub repository.','https://github.com/t4ncrypt/DiscordModify',7972,'LinkExternalSmallIcon');";
patchedB = patchedB.split(oldAbout).join(newAbout);

// The old in-screen Links group on the tancrypt overview page still pointed at GitHub and What's new.
const oldScreenLinks = "B('changes','What\\'s new','Changes in each release.',N+'/blob/main/CHANGELOG.md',11733,'SparklesIcon'),B('issues','Report a problem','Opens a new issue on GitHub.',N+'/issues/new/choose',12113,'BugIcon'),B('source','Source code','tancrypt on GitHub. Free and open source (GPL-3.0).',N,7972,'LinkExternalSmallIcon')";
expectCount(patchedB, oldScreenLinks, 1);
const newScreenLinks = "B('issues','Report a problem','Join the tancrypt Discord server.','https://discord.gg/zNmPs6hKN',12113,'BugIcon'),B('source','App source','Open the tancrypt GitHub repository.','https://github.com/t4ncrypt/DiscordModify',7972,'LinkExternalSmallIcon')";
patchedB = patchedB.split(oldScreenLinks).join(newScreenLinks);

// Badge grant confirm: go straight to React Native's Alert so the Add hours button cannot be swallowed by Discord's alerts.show path, and show the error in the panel when reporting fails.
const oldConfirm = "()=>M('Add hours now?','Last chance. This can get your account suspended or banned, and it can\\'t be undone.','Add hours',()=>{E(H)})";
expectCount(patchedB, oldConfirm, 1);
const newConfirm = "()=>{const q=r('Add hours now?'),w=r('Last chance. This can get your account suspended or banned, and it can\\'t be undone.'),z=r('Add hours');if(e.RN&&e.RN.Alert&&typeof e.RN.Alert.alert==='function')e.RN.Alert.alert(q,w,[{text:r('Cancel'),style:'cancel'},{text:z,style:'destructive',onPress:()=>{E(H)}}]);else M(q,w,z,()=>{E(H)})}";
patchedB = patchedB.split(oldConfirm).join(newConfirm);
const oldDated = "B(r('They\\'re dated like real play: spread over your past days at afternoon, evening and weekend hours, with days off and never more than 2 games at once. Each time picks up on older days, so no day is filled twice. They show on your badge within 72 hours.')),A('grant'";
expectCount(patchedB, oldDated, 1);
patchedB = patchedB.replace(oldDated, oldDated.replace(")),A('grant'", ")),ht.error?B(r('Couldn\\'t report to Discord. Trying again soon.')):null,A('grant'"));
// Auto Badge handoff pause: say plainly that the pause keeps the account signed in.
patchedB = replaceOnce(
  patchedB,
  "if(ht.error)c.push(r('Couldn\\'t report to Discord. Trying again soon.'));",
  "if(ht.error==='paused')c.push(r('Paused so Discord doesn\\'t sign you out. Turn Badges off and on to try again.'));else if(ht.error)c.push(r('Couldn\\'t report to Discord. Trying again soon.'));"
);

// syntax check both scripts (they are function expressions / function bodies)
new Function(patched);
new Function(patchedB);

const newLit = JSON.stringify(patched);
let out = src.slice(0, start) + newLit + src.slice(i + 1, q) + JSON.stringify(patchedB) + src.slice(j + 1);
// Shared settings literal in the prelude: add the permanent-rotation default next to Games at once.
const settingsAnchor = '\\"badgesGamesAtOnce\\":2';
expectCount(out, settingsAnchor, 1);
out = out.split(settingsAnchor).join('\\"badgesGamesAtOnce\\":2,\\"badgesPermanent\\":false');
fs.writeFileSync('tancrypt/bootstrap.fixed.js', out, 'utf8');
fs.writeFileSync('core.fixed.js', patched, 'utf8');
fs.writeFileSync('code_b.fixed.js', patchedB, 'utf8');
console.log('written tancrypt/bootstrap.fixed.js', out.length, '(was', src.length + ')');
