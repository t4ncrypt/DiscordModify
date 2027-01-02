# DiscordModify (tancrypt)

Modded Discord builds for Android and Windows PC: the 72-feature tancrypt Android APK, the patched Discord Phoenix (Rust) Android client, and the PC builds for the installed Discord client (tancrypt runtime for Electron Discord, Sunbird plugin for Phoenix).

[**Downloads (v23)**](https://github.com/t4ncrypt/DiscordModify/releases/tag/v23) · [Releases](https://github.com/t4ncrypt/DiscordModify/releases) · [Changes](CHANGELOG.md) · [Support Discord](https://discord.gg/zNmPs6hKN)

**Release v23 files — 2 platforms, Original + Rust**

| Platform | Version | File | What it is |
| --- | --- | --- | --- |
| Phone (Android) | Original | [`discord-original.apk`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-original.apk) | Modded Discord 351.11 - Stable APK, 72 features in **Discord → Settings → Features** (`com.discord`) |
| Phone (Android) | Rust | [`discord-rust.apk`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-rust.apk) | Official Discord Phoenix (Rust) Android client, access gate patched, signed with a fresh key (`com.discord.phoenix`, arm64-v8a). Stock Phoenix UI; no tancrypt feature plugin yet |
| PC (Windows) | Original | [`tancrypt-pc-original.exe`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/tancrypt-pc-original.exe) | Launcher for installed Electron Discord; opens Discord with the tancrypt runtime, no Discord files modified |
| PC (Windows) | Rust | [`tancrypt-pc-rust.exe`](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/tancrypt-pc-rust.exe) | tancrypt plugin launcher for installed Discord Phoenix + Sunbird |

## Install — Phone (Android)

1. **Uninstall the original Discord app** (and any older modded build) from your phone first. Every build uses a different signing key, so Android cannot install it over the store app or an older modded build.
2. **Download from this GitHub repo only:**
   - **Original:** [discord-original.apk](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-original.apk) — Discord 351.11 - Stable (`com.discord`). Open the APK, install it, then open **Discord → Settings → Features**.
   - **Rust (Phoenix):** [discord-rust.apk](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord-rust.apk) — Discord Phoenix (`com.discord.phoenix`, arm64-v8a), patched to remove the account access gate. Install it and sign in to Phoenix. This build has no tancrypt feature plugin: Sunbird (the plugin loader used on PC) is desktop-only and does not exist on Android.
3. Every build uses a fresh RSA key, so a new install always needs the previous app removed first. The link inside the Original app (**About → App source**) opens this repository.

**Original APK:** the installed app keeps the **Discord** label and package (`com.discord`), with every in-app patch branded **tancrypt**. All 72 features are listed below.

## Install — PC (Windows)

**Original — `tancrypt-pc-original.exe`**

1. Keep the normal Discord desktop app installed (`%LOCALAPPDATA%\Discord\app-*`). No Discord files are modified.
2. Run `tancrypt-pc-original.exe`. It starts Discord with a local debugging port and attaches the tancrypt runtime; keep it running while you use Discord.
3. Click the **tancrypt** button at the bottom-left to open the panel (**Fitur**, **Tampilan**, **Akun**, **Info**). **Complete Quests automatically** and **Complete badges automatically** are in the **Fitur** tab; settings save automatically.

**Rust — `tancrypt-pc-rust.exe`**

1. Install **Discord Phoenix** and **Sunbird** first (`%LOCALAPPDATA%\Sunbird\sunbird.exe`). `tancrypt-pc-rust.exe` does not modify Discord Phoenix files.
2. Run `tancrypt-pc-rust.exe`. It writes the tancrypt plugin into `%LOCALAPPDATA%\Tancrypt\rust-home` and starts Discord Phoenix through Sunbird with that plugin home.
3. Open Sunbird's plugin settings for **tancrypt** to toggle features (all off by default): **Complete Quests automatically**, **Complete badges automatically**, hide typing, send long messages, reply without pinging, delete without a trace, keep deleted messages, translate messages, view raw data, custom CSS and custom font.
4. Options: `--prepare-only` writes the plugin without launching; `--home DIR` changes the plugin home; `--sunbird EXE` or `--discord DIR` override detected paths.

## Contact Support

Need help, found a bug, or want updates? Join the tancrypt Discord server: **[https://discord.gg/zNmPs6hKN](https://discord.gg/zNmPs6hKN)**. The same server is linked in the app under **Discord → Settings → About → Report a problem**.

## Features (72)

All 72 features are included in the APK. Turn on only what you need in **Discord → Settings → Features**.

### Messages (18)

| # | Feature | Benefit |
| --- | --- | --- |
| 1 | **Favourite any image or video** | Star any image or video to keep it in your GIF favourites. |
| 2 | **Skip delete confirmation** | Deletes messages without asking first. Can't be undone. |
| 3 | **Keep deleted messages** | Deleted messages stay in chat, and edits keep their history. |
| 4 | **Jump to first message** | A button to jump to the start of any chat. |
| 5 | **Double-tap to reply** | Double-tap to reply, or to edit your own message. |
| 6 | **Translate messages** | Shows messages in your language, using Google Translate. |
| 7 | **Message highlights** | Pick bar width and colors for replies, mentions and deleted messages. |
| 8 | **Hide blocked or ignored messages** | Removes the "blocked messages" and "ignored messages" rows from chat. |
| 9 | **Bulk delete messages** | Select multiple messages in chat and delete them all at once. |
| 10 | **Load full-quality images** | Pictures in chat and full screen load as uploaded, not as Discord's smaller, compressed copy. |
| 11 | **Always trust links and files** | Opens links and files without Discord's "Are you sure?" warnings. |
| 12 | **Skip pin confirmation** | Pins and unpins messages without asking first. |
| 13 | **Banners in Do Not Disturb** | New messages still pop up at the top while you're on Do Not Disturb, without a sound. |
| 14 | **Download voice messages** | A Download button under each voice message saves it to your phone. |
| 15 | **Edit without the (edited) mark** | Only works when your message is the latest in the chat. Others see a new message, not an edit. |
| 16 | **Delete without a trace** | Blanks your message before deleting it, so message loggers have nothing to keep. |
| 17 | **Edit messages locally** | Change how any message reads on this phone. Only you see it. |
| 18 | **Keep media playing** | Voice messages and audio keep playing when you leave Discord or turn off the screen, and videos pop out into a small window. |

### Sending & Attachments (12)

| # | Feature | Benefit |
| --- | --- | --- |
| 19 | **Show file sizes when attaching** | Photos and videos in the picker show their size. |
| 20 | **Send audio as voice messages** | Audio files are sent as voice messages. Android 10 or newer. |
| 21 | **Send Nitro stickers and emojis as links** | Sends Nitro emojis and stickers as links that show as the image. |
| 22 | **Hide typing indicator** | Others won't see when you're typing. |
| 23 | **Send long messages** | Type past the limit. Long messages are sent in parts. |
| 24 | **Fix link previews** | Links to X, Instagram, TikTok, Tumblr and more show the post. |
| 25 | **Bring back Tenor GIFs** | Tenor GIFs show in Discord's GIF picker again. |
| 26 | **Anonymous file names** | Files you send get a random name instead of the one on your phone. |
| 27 | **Tap mentions to open profiles** | Tap an @mention in the message bar to see who it is. |
| 28 | **Expand the message bar** | A button in the corner of the message bar opens it up tall, so you can see more of what you type. |
| 29 | **Reply without pinging** | Replies start with the ping off, so nobody gets pinged unless you turn it on. |
| 30 | **Compress big files** | Photos, videos and audio over Discord's file size limit are made smaller to fit as you send them, instead of being refused. |

### People & Profiles (16)

| # | Feature | Benefit |
| --- | --- | --- |
| 31 | **Copy profile bios** | Hold a bio to select and copy it. |
| 32 | **Pastel name colors** | Names without a role color get a soft pastel one. |
| 33 | **Show device indicators** | Shows which devices people are on, next to their names. |
| 34 | **User and server reviews** | Read and write ReviewDB reviews on profiles and servers. |
| 35 | **Fix unknown mentions** | Shows names instead of @unknown-user. |
| 36 | **User activity notifications** | Get notified when chosen people change status, type or message. |
| 37 | **Account switcher** | Switch between Discord accounts in one tap. |
| 38 | **Show owner and mod tags** | Shows an Owner, Admin, Manager or Mod tag next to people's names in chat. |
| 39 | **Alert when you're removed** | Get a heads-up when a friend unfriends you, or a server kicks or bans you. |
| 40 | **Leave group DMs silently** | Leave group DMs without the "left the group" message. |
| 41 | **Show timeout duration** | A tag next to timed-out people says how long until they can talk again. |
| 42 | **Listen along** | Play what a friend is listening to on Spotify, from their profile. Needs Spotify Premium. |
| 43 | **HypeSquad house** | Join or leave a HypeSquad house from here. |
| 44 | **Custom idle time** | Choose when Discord sets you to Idle, or never. |
| 45 | **Mutual group DMs** | Profiles show the group DMs you share with that person. |
| 46 | **Platform spoof** | Show as desktop, web or console instead of mobile. Discord doesn't allow this. |

### Servers & Channels (9)

| # | Feature | Benefit |
| --- | --- | --- |
| 47 | **Show hidden channels** | Channels you can't open show with a lock. Messages stay hidden. |
| 48 | **Read all button** | A button that marks servers and DMs as read. |
| 49 | **Server info** | Hold a server's icon to see its details, boosts and friends there. |
| 50 | **Edit servers locally** | Give any server your own name and icon. Only you see them. |
| 51 | **Clean channel names** | Removes emoji and symbols from channel names, and can show spaces instead of dashes. |
| 52 | **Preview servers without joining** | Open a server from its ID or invite link and read it without joining. |
| 53 | **Clone emojis and stickers** | Tap a custom emoji or sticker in chat to add it to one of your servers. |
| 54 | **Fast delete channels** | Delete channels without the confirmation, or from the channel menu. There is no undo. |
| 55 | **Pause invites** | Hold a server's icon to pause or resume its invites. Needs Manage Server. |

### Quests & Badges (2)

| # | Feature | Benefit |
| --- | --- | --- |
| 56 | **Complete Quests automatically** | Finishes video, Play and Activity Quests in the background. |
| 57 | **Complete badges automatically** | Plays real PC games in the background for game time and unique games. |

### Appearance & Themes (10)

| # | Feature | Benefit |
| --- | --- | --- |
| 58 | **Use your phone's font** | Replaces Discord's font everywhere with your phone's or one you import. Android 9 or newer. |
| 59 | **Use your phone's emojis** | In chat, reactions and the emoji picker, or from an emoji font you import. |
| 60 | **Features** | A shortcut to Features next to the notifications bell. |
| 61 | **Unlock app icons** | Use any Discord app icon without Nitro. |
| 62 | **Unlock Nitro themes** | Use Discord's gradient themes without Nitro, on this phone. |
| 63 | **Custom themes** | Install Revenge and Vendetta color themes from a link. |
| 64 | **Material You colors** | Colors Discord to match your wallpaper, in light and dark. |
| 65 | **Icon packs** | Replace Discord's icons with community icon packs or a custom pack. |
| 66 | **Remove anything** | Tap a button you never use to remove it, right where it is. |
| 67 | **Full-screen chat in landscape** | Chat fills the screen sideways. Swipe from the left for servers and channels. |

### Advanced & Calls (5)

| # | Feature | Benefit |
| --- | --- | --- |
| 68 | **Unlock Discord experiments** | Adds Dev Tools to Settings, to try features Discord is still testing. |
| 69 | **Keep Bluetooth audio clear in calls** | Headphones stay in music quality in calls. Your phone's mic picks up your voice. |
| 70 | **Voice channel options** | Choose the volume, audio output and sounds for voice channels. |
| 71 | **View raw data** | Hold a message, channel, server, person or role to see its raw data and copy it. |
| 72 | **Fake deafen** | Look deafened in a call while you can still hear. Choose whether your mic stays muted. |

## Repository layout

| Path | What it is |
| --- | --- |
| `patch_bootstrap.cjs` | Node script that rebuilds `core.fixed.js`, `code_b.fixed.js` and `tancrypt/bootstrap.fixed.js` from the tancrypt baseline chunks and applies every tancrypt patch |
| `patch_bundle.py` | Retiles the HBC98 prelude in `assets/index.android.bundle` so the patched runtime is what actually runs at boot |
| `resign_apk.py` | Repacks the base APK: replaces the bundle, all patched dex files, and the runtime assets under `assets/tancrypt/`; signs with APK Signature Scheme v2 using a fresh RSA 2048 key |
| `verify_fixed.py` | Checks the built APK (entry diffs, v2 signature, cert CN `tancrypt`, 16 KB alignment, embedded assets, zero old brand tokens) |
| `audit_build.py` | Full feature audit of sources, i18n and the built APK |
| `test_core.js` | Node vm harness for the settings setter |
| `hbc.py`, `prelude_lib.py` | HBC98 bytecode reader/rebuilder used by the bundle patcher |
| `core.js`, `CODE_B.js` | tancrypt baseline runtime chunks (core + settings UI) |
| `tancrypt/bootstrap.js` | tancrypt baseline bootstrap runtime |
| `core.fixed.js`, `code_b.fixed.js`, `tancrypt/bootstrap.fixed.js` | Patched runtime outputs |
| `tancrypt/i18n_fixed/*.json` | Translation files for all 29 locales |
| `dex_fixed/classes*.dex` | Patched dex files with the native tancrypt classes and hooks (11 files) |
| `publish_github.py` | Builds a draft release, uploads `dist/discord.apk`, then publishes it |
| `check_links.py`, `gh_check.py` | Full-download + SHA-256 checks for LAN and GitHub links |

## Build from source

Requirements: Node.js 20+, Python 3.10+ (`pip install cryptography`), and the original **Discord 351.11 - Stable** APK placed in the repo root as `Discord_351.11 - Stable.apk`.

```bash
node patch_bootstrap.cjs
python patch_bundle.py
python resign_apk.py
python verify_fixed.py
python audit_build.py
```

Output: `Discord_351.11 - Stable.fixed.apk`.

Publish a release:

```bash
mkdir -p dist
cp "Discord_351.11 - Stable.fixed.apk" dist/discord.apk
GITHUB_TOKEN=<token> NO_PROXY=* python publish_github.py v23 "notes"
```

`publish_github.py` creates the release as a draft, uploads `discord.apk`, and only then publishes it, so the `releases/latest/download/discord.apk` link never points at a missing asset.

## Credits & license

Based on [Venus Patches](https://github.com/VenusIsJaded/Venus-Patches) by VenusIsJaded (GPL-3.0). Licensed under GPL-3.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
