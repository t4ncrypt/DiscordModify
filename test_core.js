const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync('core.fixed.js', 'utf8');
console.log('core head', JSON.stringify(src.slice(0, 80)));
console.log('core tail', JSON.stringify(src.slice(-120)));
const bs = fs.readFileSync('tancrypt/bootstrap.fixed.js', 'utf8');
const m = bs.match(/const settings=JSON\.parse\("((?:[^"\\]|\\.)*)"\)/);
const settings = JSON.parse(JSON.parse('"' + m[1] + '"'));
console.log('settings badgesPermanent', settings.badgesPermanent, Object.prototype.hasOwnProperty.call(settings, 'badgesPermanent'));
const features = { badges: true };
const g = { console, setTimeout, clearTimeout, setInterval, clearInterval, Date, Math, JSON, Promise, Object, Array, String, Number, Boolean, RegExp, Error, Map, Set, WeakMap, WeakSet, parseInt, parseFloat, isNaN, isFinite, encodeURIComponent, decodeURIComponent, Intl };
try {
  const code = src.trim().replace(/;\s*$/, '');
  const fn = vm.runInNewContext('(' + code + ')', { console });
  const api = fn(g, features, '1.21.1', '351.11', settings, { storage: 'ready' }, {}, '');
  console.log('api keys', Object.keys(api));
  console.log('before', settings.badgesPermanent);
  settings.badges = true;
  const r1 = api.setSetting('badgesPermanent', true);
  console.log('set true ->', r1, settings.badgesPermanent);
  const r2 = api.setSetting('badgesPermanent', false);
  console.log('set false ->', r2, settings.badgesPermanent);
  const r3 = api.setSetting('badgesCycleMinutes', 30);
  console.log('set minutes ->', r3, settings.badgesCycleMinutes);
} catch (e) {
  console.log('ERR', e && e.stack || e);
}
