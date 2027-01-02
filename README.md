# DiscordModify

Modded Discord builds for Android and Windows PC. Every build ships the same **72-feature catalog including Auto Quests and Auto Badges**, with an Original build (the full feature set) and a Rust build (Discord Phoenix powered by Sunbird on desktop, and a patched Phoenix client on Android).

[**Downloads (v26)**](https://github.com/t4ncrypt/DiscordModify/releases/tag/v26) · [Releases](https://github.com/t4ncrypt/DiscordModify/releases) · [Changes](CHANGELOG.md) · [Support Discord](https://discord.gg/zNmPs6hKN)

**Release v26 files — 2 platforms, Original + Rust**

| Platform | Version | File | What it is |
| --- | --- | --- | --- |
| Phone (Android) | Original | [`discord-original.apk`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-original.apk) | Modded Discord 351.11 - Stable APK, all 72 features in **Discord → Settings → Features** (`com.discord`) |
| Phone (Android) | Rust | [`discord-rust.apk`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-rust.apk) | Patched Discord Phoenix (Rust) Android client (`com.discord.phoenix`, arm64-v8a), access gate patched; stock Phoenix UI, no plugin bundled |
| PC (Windows) | Original | [`discord-pc-original.exe`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-pc-original.exe) | Installer/patcher for the installed Electron Discord. Adds the Mods panel directly inside Discord (`Discord → Mods`) with 27 desktop features including Auto Quests and Auto Badges; uninstall restores the original loader |
| PC (Windows) | Rust | [`discord-pc-rust.exe`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-pc-rust.exe) | Bundled Sunbird + `phoenix.dll` + Mods plugin launcher for an installed Discord Phoenix. Extracts Sunbird, prepares the plugin, and opens Phoenix through Sunbird |

**Browser extension (Chromium):** [`tancrypt-auto-quest-1.9.5.zip`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/tancrypt-auto-quest-1.9.5.zip) — all pending quests on `discord.com/quest-home` (Watch Video, Play Game, Play Activity, Stream, Achievement) run together.

## What's inside

- **Phone Original:** all **72 features including Auto Quests and Auto Badges** in **Discord → Settings → Features**. Auto Quests runs every video, Play and Activity Quest at the same time in the background. Auto Badges plays real PC games in the background for game time and unique games, with Permanent rotation. Full feature list and benefits below.
- **Phone Rust:** official Discord Phoenix (Rust Android client) with the account access gate patched and signed with a fresh key. Stock Phoenix UI; the tancrypt plugin and Sunbird are desktop-only and are not included in this APK.
- **PC Original:** **27 desktop features including Auto Quests and Auto Badges**, shown inside Discord under the **Mods** button; Android-only entries are hidden from the panel. Features that have options show a collapsible `>` button that opens their options inside the row (Quest options: video/Play/Activity, auto-enroll; Badge options: game time, unique games, Permanent, cycle interval, games at once; plus font, accent color, highlight color, theme CSS, translate language, platform spoof mode, watched users and HypeSquad buttons).
- **Browser extension:** `tancrypt-auto-quest-1.9.5.zip` for Chromium browsers finishes pending Discord quests on `discord.com/quest-home` with no account login, license key, or activation; it uses the Discord session already open in the tab.
- **PC Rust:** bundled Sunbird runtime plus the Discord Mods plugin for Discord Phoenix with Auto Quests, Auto Badges, hide typing, send long messages, reply without pinging, delete without a trace, keep deleted messages, translate messages, view raw data, custom CSS and custom font. Auto Quests runs every Video, Play and Activity Quest at the same time. The plugin is loaded through Sunbird's plugin loader (`PHOENIX_HOME`).

## Install — Phone (Android)

1. **Uninstall the original Discord app** (and any older modded build) from your phone first. Every build uses a fresh RSA signing key, so Android cannot install over the store app or an older modded build.
2. **Download from this GitHub repo only:**
   - **Original:** [discord-original.apk](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-original.apk) — Discord 351.11 - Stable (`com.discord`). Install, open **Discord → Settings → Features**, and toggle the 72 features.
   - **Rust (Phoenix):** [discord-rust.apk](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-rust.apk) — Discord Phoenix (`com.discord.phoenix`, arm64-v8a). Install and sign in to Phoenix. This is patched stock Phoenix only; no tancrypt plugin is inside, because Sunbird and its plugin loader are desktop-only.
3. Every build uses a fresh RSA key, so a new install always needs the previous app removed first. The link inside the Original app (**About → App source**) opens this repository.

## Install — PC (Windows)

### Original — `discord-pc-original.exe`

1. Keep the normal **Discord desktop** app installed (`%LOCALAPPDATA%\Discord\app-*`). Electron Discord only; the PowerShell client and Phoenix are not touched by this build.
2. Run `discord-pc-original.exe`. The installer finds the newest `app-*` folder, backs up the original `modules\discord_desktop_core-1\discord_desktop_core\index.js` to `index.js.discord-orig`, and writes the Discord PC Original loader plus its embedded `discord_features.js` runtime into the same folder. The loader (v3) hooks Electron's `web-contents-created` event and injects the runtime only into Discord's main window; overlay and popout windows (including every `windowKey`-tagged child window) and `/overlay`, `/game-overlay`, `/popout` routes are ignored. The runtime also refuses to boot when Discord's overlay marker or sentinel is present, so the Mods panel cannot appear over games or in other apps.
3. If Discord is not running, the installer opens it. If Discord is already open, it does **not** kill it — restart Discord manually to load the panel.
4. Click the **Mods** button at the bottom-left of Discord to open the panel: **Features** and **Info**. The **Features** tab lists the 27 desktop features, including **Complete Quests automatically** and **Complete badges automatically**; Android-only entries are not shown. Features with extra settings have a `>` button on the row — click it to expand the options inside the row, like the phone version. Settings save automatically in Discord localStorage. Some gateway features take effect after a reconnect (`Ctrl+R`).
5. Options: `--discord PATH` (Discord.exe, app-* folder or Discord install folder), `--install-only` / `--no-launch`, `--status`, `--uninstall` (restores `index.js` and deletes the panel files), `--version`, `--help`.
6. The installer does not run while making changes to a running Discord process and never modifies the user's data folder. Uninstall is a clean restore of the backed-up loader.

### Rust — `discord-pc-rust.exe`

1. Install **Discord Phoenix** (`%LOCALAPPDATA%\Discord\phoenix-*`) first. The Phoenix client itself is about 714 MB and stays user-installed; this exe does not download or modify Phoenix files.
2. `discord-pc-rust.exe` bundles the official **Sunbird** launcher (`sunbird.exe`, license EUPL-1.2), `phoenix.dll` (build `2026.12.31.0135-b0b1c56af`) and the **Discord Mods** plugin. On first run it validates that the target is a real Discord install (a folder with `Discord.exe`, or an `app-*` / `phoenix-*` folder containing `Discord.exe`); other folders such as Roblox or Windows are rejected before anything is written or launched. It then extracts Sunbird to `%LOCALAPPDATA%\Sunbird`, writes `version.txt` so Sunbird uses the bundled DLL, writes `discord.txt` pointing at `%LOCALAPPDATA%\Discord`, prepares the plugin home at `%LOCALAPPDATA%\Discord\phoenix-mod` (`plugins\discord-mods.js` and `plugins.json`), and starts `sunbird.exe` with `PHOENIX_HOME` set to that home.
3. Open Sunbird's plugin settings for **Discord Mods** to toggle features. All automation switches are off by default; Auto Quests and Auto Badges can be turned on separately. The plugin exposes quest and badge automation plus hide typing, send long messages, reply without pinging, delete without a trace, keep deleted messages, translate messages, view raw data, custom CSS and custom font.
4. Options: `--prepare-only` writes the plugin and bundled Sunbird files without launching Phoenix, `--home DIR` overrides the plugin home, `--sunbird-dir DIR` overrides where Sunbird is extracted, `--discord DIR` overrides the Discord folder, `--version`, `--help`.
5. Sunbird is distributed under the EUPL-1.2; its license notice is included with the bundled runtime.

## Uninstall — PC (PowerShell)

### PC Original — restore Discord

Open **PowerShell** (no admin needed) and run the uninstall option. Close Discord first so it reloads the stock loader on next start:

```powershell
& "$env:USERPROFILE\Downloads\discord-pc-original.exe" --uninstall
```

If the exe is not in `Downloads`, use its full path. The command restores `index.js` from `index.js.discord-orig` (or the stock loader if the backup is missing) and deletes `discord_features.js` in `%LOCALAPPDATA%\Discord\app-*\modules\discord_desktop_core-1\discord_desktop_core`, then restart Discord. The Mods button and panel are gone.

If the exe is already deleted, restore manually in PowerShell:

```powershell
$base = "$env:LOCALAPPDATA\Discord"
Get-ChildItem "$base\app-*" -Directory | ForEach-Object {
  $core = Join-Path $_.FullName "modules\discord_desktop_core-1\discord_desktop_core"
  if (Test-Path (Join-Path $core "index.js.discord-orig")) {
    Copy-Item (Join-Path $core "index.js.discord-orig") (Join-Path $core "index.js") -Force
    Remove-Item (Join-Path $core "index.js.discord-orig") -Force
  } else {
    Set-Content (Join-Path $core "index.js") "module.exports = require('./core.asar');"
  }
  Remove-Item (Join-Path $core "discord_features.js") -Force -ErrorAction SilentlyContinue
}
```

Restart Discord after running it.

### PC Rust — remove Sunbird and the Mods plugin

Close Discord Phoenix, Sunbird and any `discord-pc-rust.exe` window, then run in **PowerShell**:

```powershell
Remove-Item "$env:LOCALAPPDATA\Discord\phoenix-mod" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "$env:LOCALAPPDATA\Sunbird" -Recurse -Force -ErrorAction SilentlyContinue
```

`phoenix-mod` holds the Mods plugin; `Sunbird` holds the bundled `sunbird.exe`, `phoenix.dll`, `version.txt` and `discord.txt`. Phoenix itself stays installed and untouched. Delete `discord-pc-rust.exe` to remove the launcher too; running it again reinstalls the plugin.

## Contact Support

Need help, found a bug, or want updates? Join the **tancrypt Discord server**: **[https://discord.gg/zNmPs6hKN](https://discord.gg/zNmPs6hKN)**. The same server is linked in the app under **Discord → Settings → About → Report a problem**.

## Features (72) — detailed list and benefits

All 72 features are included in the Phone Original APK and documented here for every build. The PC Original panel shows the 27 features that map to desktop Discord; Android-only entries are hidden from the panel. Feature options open inside a collapsible `>` group on the feature row. The PC Rust Sunbird plugin exposes the automation and message-tool subset listed in its settings.

### Messages (18)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 1 | **Favourite any image or video** | Star any image or video in chat to add it to your GIF favourites. Saves media you reuse often so you do not have to scroll back or download it again. |
| 2 | **Skip delete confirmation** | Deletes your messages without asking first. Faster cleanup in busy chats; there is no undo. |
| 3 | **Keep deleted messages** | Deleted messages stay visible in chat, and edits keep their full history. A message log records what was removed or changed, even when the sender deletes it. |
| 4 | **Jump to first message** | Adds a button that jumps to the very start of any chat. Useful for reading old conversations or server history without endless scrolling. |
| 5 | **Double-tap to reply** | Double-tap a message to reply to it, or double-tap your own message to edit it. Skips the long-press menu for the two most common actions. |
| 6 | **Translate messages** | Shows messages in your chosen language using Google Translate. PC builds default to English (`en`); Phone Original has a language picker and ignore list. Read conversations in other languages in place. |
| 7 | **Message highlights** | Pick bar width and colors for replies, mentions and deleted messages. Important messages stand out at a glance in fast-moving chats. |
| 8 | **Hide blocked or ignored messages** | Removes the “blocked messages” and “ignored messages” rows from chat. Keeps the conversation clean instead of leaving placeholder rows. |
| 9 | **Bulk delete messages** | Select multiple messages in chat and delete them all at once. Your selection follows across chats, servers and DMs, with a Review sheet before deletion. |
| 10 | **Load full-quality images** | Pictures in chat and full screen load as uploaded instead of Discord's compressed copy. See detail, text and screenshots clearly without opening the original elsewhere. |
| 11 | **Always trust links and files** | Opens links and files without Discord's “Are you sure?” warnings. Fewer interruptions when opening links you already trust. |
| 12 | **Skip pin confirmation** | Pins and unpins messages without asking first. One tap instead of two-step confirmation. |
| 13 | **Banners in Do Not Disturb** | New messages still pop up at the top of the screen while you are on Do Not Disturb, without a sound or buzz. Stay informed without leaving DND mode silent. |
| 14 | **Download voice messages** | Adds a Download button under each voice message. Saves the recording to your phone instead of requiring a screen recording or external tool. |
| 15 | **Edit without the (edited) mark** | Edits your message without the “(edited)” tag. Works only while your message is the latest in the chat; others see a new message, not an edit. |
| 16 | **Delete without a trace** | Blanks your message right before deleting it. Message loggers have nothing to keep and other users waiting on the screen cannot read the old text. |
| 17 | **Edit messages locally** | Changes how any message reads on this device only. Nobody else sees the change; it is restorable and kept in local backups. |
| 18 | **Keep media playing** | Voice messages and audio keep playing when you leave Discord or turn off the screen, and videos pop out into a small window. Listen or watch while using other apps. |

### Sending & Attachments (12)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 19 | **Show file sizes when attaching** | Photos and videos in the attachment picker show their size. Avoid sending a huge file by accident or hitting the upload limit without warning. |
| 20 | **Send audio as voice messages** | Audio files are sent as voice messages. Android 10 or newer; makes music clips and audio notes play inline as voice bubbles. |
| 21 | **Send Nitro stickers and emojis as links** | Sends Nitro emojis and stickers as links that render as the image. Share Nitro-only expressions without a Nitro subscription. |
| 22 | **Hide typing indicator** | Others will not see when you are typing. Compose long messages privately without the “typing…” signal. |
| 23 | **Send long messages** | Type past Discord's character limit. Long messages are split into parts and sent in order, including long posts and scheduled edits. |
| 24 | **Fix link previews** | Links to X, Instagram, TikTok, Reddit, Tumblr and more show the post preview instead of a bare link. Keeps social links readable in chat. |
| 25 | **Bring back Tenor GIFs** | Shows Tenor GIFs in Discord's GIF picker again. Restores a GIF source many chats rely on. |
| 26 | **Anonymous file names** | Files you send get a random name instead of the one on your device. Avoid leaking filenames that contain your real name, context or file path. |
| 27 | **Tap mentions to open profiles** | Tap an @mention in the message bar to see who it is. Check the right person before pinging or replying. |
| 28 | **Expand the message bar** | A button in the corner of the message bar opens it tall. See more of a long message you are writing before sending. |
| 29 | **Reply without pinging** | Replies start with the ping off, so nobody is pinged unless you turn it back on. Reply in context without sending notifications. |
| 30 | **Compress big files** | Photos, videos and audio over Discord's file size limit are compressed to fit as you send them instead of being refused. Share large media on the first try. |

### People & Profiles (16)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 31 | **Copy profile bios** | Hold a bio to select and copy it. Saves text from profiles without retyping or screenshotting. |
| 32 | **Pastel name colors** | Names without a role color get a soft pastel color. Makes plain chats easier to scan and visually distinct. |
| 33 | **Show device indicators** | Shows which devices people are on next to their names. Know whether someone is on desktop, mobile or web before expecting a quick reply. |
| 34 | **User and server reviews** | Read and write ReviewDB reviews on profiles and servers. Check reputation before trading, joining or messaging someone. |
| 35 | **Fix unknown mentions** | Shows names instead of `@unknown-user`. Mentions remain readable after nicknames change or the member list fails to load. |
| 36 | **User activity notifications** | Get notified when chosen people change status, type or send messages. Includes an Activity log of status changes, typing and messages for the people you watch. |
| 37 | **Account switcher** | Switch between saved Discord accounts in one tap. Keeps the same theme across accounts and labels notifications by account. |
| 38 | **Show owner and mod tags** | Shows an Owner, Admin, Manager or Mod tag next to people's names in chat. Spot staff immediately without opening profiles. |
| 39 | **Alert when you are removed** | Get a heads-up when a friend unfriends you, or a server kicks or bans you. Know when your access changes. |
| 40 | **Leave group DMs silently** | Leave a group DM without the “left the group” message. Exit quietly without notifying everyone. |
| 41 | **Show timeout duration** | A tag next to timed-out people counts down until they can talk again. Understand how long a timeout lasts at a glance. |
| 42 | **Listen along** | Play what a friend is listening to on Spotify from their profile. Needs Spotify Premium; follow along at the same spot as the song changes. |
| 43 | **HypeSquad house** | Join or leave a HypeSquad house from the panel. Change Bravery, Brilliance or Balance without digging through Discord's settings. |
| 44 | **Custom idle time** | Choose how long Discord waits before setting you to Idle, or never. Keep your status active for your own schedule. |
| 45 | **Mutual group DMs** | Profiles list the group DMs you share with that person. Find shared groups without searching your DM list. |
| 46 | **Platform spoof** | Show as desktop, web or console instead of mobile. Discord does not allow this; use knowingly, as it changes what others see. |

### Servers & Channels (9)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 47 | **Show hidden channels** | Channels you cannot open show with a lock icon. Messages stay hidden, but you can see a server has channels you do not have access to. |
| 48 | **Read all button** | Adds a button that marks servers and DMs as read. Clears the unread badge across the list in one tap, muted servers included. |
| 49 | **Server info** | Hold a server's icon to see its details, boosts and which friends are in it. Check a server without opening its settings. |
| 50 | **Edit servers locally** | Give any server your own name and icon. Only you see the changes, making servers easier to recognise. |
| 51 | **Clean channel names** | Removes emoji and symbols from channel names and can show spaces instead of dashes. Makes channel lists easier to read. |
| 52 | **Preview servers without joining** | Open a server from its ID or invite link and read it without joining. Check a community before it appears in your server list. |
| 53 | **Clone emojis and stickers** | Adds an “Add to a server” button to custom emojis and stickers in chat. Copy expressions to your own server without uploading files manually. |
| 54 | **Fast delete channels** | Deletes channels without confirmation, or straight from the channel menu. There is no undo; intended for owners and mods who manage channels often. |
| 55 | **Pause invites** | Hold a server's icon to pause or resume invites until you resume them. Needs Manage Server; useful during raids or maintenance. |

### Quests & Badges (2)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 56 | **Complete Quests automatically** | Auto-enrolls in available Quests and finishes video, Play and Activity Quests in the background. PC desktop heartbeats use a separate desktop-bound token so the account stays logged in. Auto Quests runs while Discord is open and tracks each quest's progress. |
| 57 | **Complete badges automatically** | Plays real PC games in the background for game time and unique games badges. Configure game time badges, unique games badges, Permanent game mode, cycle interval and games at once. On desktop, badge requests pause on failure instead of logging the account out. |

### Appearance & Themes (10)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 58 | **Use your phone's font** | Replaces Discord's font everywhere with your phone's system font or an imported font. Android 9 or newer. On PC, use the **Custom font** setting in the panel or plugin instead. |
| 59 | **Use your phone's emojis** | Uses your phone's emoji style in chat, reactions and the emoji picker, or an imported emoji font. Android-only system emoji replacement. |
| 60 | **Features** | Adds a shortcut to **Features** next to the notifications bell. Reach the feature list from any screen. |
| 61 | **Unlock app icons** | Use any Discord app icon without Nitro. Change the launcher icon to the style you want. |
| 62 | **Unlock Nitro themes** | Use Discord's gradient themes without Nitro on this device. Unlock the premium theme picker locally. |
| 63 | **Custom themes** | Install Revenge and Vendetta color themes from a link. Apply community themes or your own CSS; PC builds have a custom CSS box. |
| 64 | **Material You colors** | Colors Discord to match your wallpaper in light and dark mode. Android-only dynamic color support. |
| 65 | **Icon packs** | Replace Discord's icons with community icon packs or a custom pack. Change the whole UI icon set. |
| 66 | **Remove anything** | Tap a button you never use to remove it right where it is. Declutter message menus, rows and quick reactions. |
| 67 | **Full-screen chat in landscape** | Chat fills the screen sideways and you swipe from the left for servers and channels. More reading room on phones in landscape. |

### Advanced & Calls (5)

| # | Feature | What it does — benefit |
| --- | --- | --- |
| 68 | **Unlock Discord experiments** | Adds Dev Tools to Settings so you can try features Discord is still testing. Access experimental builds on your account. |
| 69 | **Keep Bluetooth audio clear in calls** | Headphones stay in music quality during calls while your phone's mic picks up your voice. Avoids the muffled headset profile on Android. |
| 70 | **Voice channel options** | Choose volume, audio output and sounds for voice channels. Tune calls without changing system-wide audio. |
| 71 | **View raw data** | Hold a message, channel, server, person or role to see its raw JSON and copy it. Useful for debugging, bots and understanding what Discord sends. PC builds expose it through message actions. |
| 72 | **Fake deafen** | Looks deafened in a call while you can still hear. Choose whether your mic stays muted; gives the appearance of deafen without losing audio. |

## Repository layout

| Path | What it is |
| --- | --- |
| `patch_bootstrap.cjs` | Node script that rebuilds `core.fixed.js`, `code_b.fixed.js` and `tancrypt/bootstrap.fixed.js` from the baseline chunks and applies every tancrypt patch |
| `patch_bundle.py` | Retiles the HBC98 prelude in `assets/index.android.bundle` so the patched runtime is what actually runs at boot |
| `resign_apk.py` | Repacks the base APK: replaces the bundle, all patched dex files and runtime assets, then signs with APK Signature Scheme v2 using a fresh RSA 2048 key |
| `verify_fixed.py` | Checks the built APK: entry diffs, v2 signature, cert CN `tancrypt`, 16 KB alignment, embedded assets and zero old brand tokens |
| `audit_build.py` | Full feature audit of sources, i18n and the built APK |
| `pc/tancrypt_pc_original/launcher.js` | Discord PC Original installer: wraps Electron Discord's `discord_desktop_core` loader, embeds the panel runtime, supports install/status/uninstall |
| `pc/tancrypt_pc_original/runtime.js` | Discord PC Original renderer runtime (panel, 72-feature catalog, desktop controls, Auto Quests and Auto Badges) |
| `pc/tancrypt_pc_rust/launcher.js` | Discord PC Rust launcher: extracts bundled Sunbird, writes the Mods plugin home, sets `PHOENIX_HOME`, starts Sunbird |
| `pc/tancrypt_pc_rust/plugin_src.js` | Discord Mods Sunbird plugin (QuickJS/Phoenix API) |
| `pc/tancrypt_pc_rust/build_exe.js`, `pc/tancrypt_pc_original/build_exe.js` | Node SEA builders that embed runtime, plugin and Sunbird assets into the two PC executables |
| `pc/tools/` | Official Sunbird Windows x86_64 executable, `phoenix.dll`, version metadata and `SUNBIRD-LICENSE.txt` (EUPL-1.2) |
| `pc_static_test.js`, `pc_rust_plugin_test.js` | Node vm/static tests for the PC Original runtime and PC Rust plugin without launching Discord or Sunbird |
| `publish_github.py` | Builds a draft release, uploads assets and only then publishes |
| `check_links.py` | Full-download and SHA-256 checks for LAN and GitHub links |

## Build from source

### Phone Original APK

Requirements: Node.js 20+, Python 3.10+ (`pip install cryptography`), and the original **Discord 351.11 - Stable** APK placed in the repo root as `Discord_351.11 - Stable.apk`.

```bash
node patch_bootstrap.cjs
python patch_bundle.py
python resign_apk.py
python verify_fixed.py
python audit_build.py
```

Output: `Discord_351.11 - Stable.fixed.apk`.

Phone Rust APK: built from official Phoenix (`com.discord.phoenix`) with the access-gate patch applied by the Phoenix patcher and signed with a fresh RSA key. It contains no tancrypt plugin or Sunbird files.

### PC executables

Requirements: Node.js 22+ with SEA support, Windows, and the official Sunbird files in `pc/tools/` (already included in this repository).

```bash
node pc/tancrypt_pc_original/build_exe.js   # -> pc/dist/discord-pc-original.exe
node pc/tancrypt_pc_rust/build_exe.js       # -> pc/dist/discord-pc-rust.exe
node pc_static_test.js
node pc_rust_plugin_test.js
```

Publish a release:

```bash
GITHUB_TOKEN=<token> python publish_github.py v24 "notes"
```

## Credits & license

- Based on [Venus Patches](https://github.com/VenusIsJaded/Venus-Patches) by VenusIsJaded (GPL-3.0). Licensed under GPL-3.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
- Desktop Rust build bundles the official [Sunbird](https://github.com/sunbird-tools/sunbird) launcher and Phoenix loader under the EUPL-1.2; see `pc/tools/SUNBIRD-LICENSE.txt`.
