# Changelog

## v26 (2027-01-02)

### Roblox overlay isolation
- **PC Original — `discord-pc-original.exe`:** loader v3 now injects only into Discord's real main window. It rejects overlay and popout windows (including every `windowKey`-tagged child window) and `/overlay`, `/game-overlay`, `/popout` routes. The runtime also refuses to boot when Discord's overlay marker or sentinel is present. Reinstalling over an older loader updates it while keeping the original `index.js.discord-orig` backup.
- **PC Rust — `discord-pc-rust.exe`:** the plugin now runs only inside Discord Phoenix (`phoenix.discord`, `phoenix.settings`, `phoenix.ui` required, plus a `discord.com` host when a host is exposed). The launcher accepts only real Discord install folders (top-level `Discord.exe`, or an `app-*` / `phoenix-*` folder containing `Discord.exe`); paths such as Roblox or Windows are rejected before `discord.txt` is written or Sunbird starts.

### Quest response parsing and speed
- **Phone Original, PC Original, PC Rust:** quest responses unwrap `quest_user_status` / `questUserStatus` / `user_status` / `userStatus` / root payloads, fall back between `WATCH_VIDEO` and `WATCH_VIDEO_ON_MOBILE`, and read `completed_at` / `completedAt` from the wrapper or root. Fixes quests stuck on Watch Video when Discord returns a wrapped status.
- **Phone Original — `discord-original.apk`:** video progress now advances in `floor(timestamp) + 8` steps, caps the allowed timestamp at the target, accepts final progress at or above the target as complete, and limits Play/Activity heartbeats to 12 seconds.
- **PC Original — `discord-pc-original.exe` (24.3.0)** and **PC Rust — `discord-pc-rust.exe` (24.2.0):** video quests try a one-shot jump to the target timestamp, then fall back to enrollment-anchored pacing with a 12-second grace, 8-second steps, floor timestamps and a 120-second stall timeout. Play/Activity heartbeats run every ~12–15 seconds instead of waiting for the remaining time to drop under 60 seconds; at target they send `terminal: true` with 3 retries and report a clear error if Discord stops counting.
- **Browser extension — `tancrypt-auto-quest-1.9.5.zip`:** default speed mode is now `turbo`; a stored `safe` preference is still honored.
- **Phone Rust — `discord-rust.apk`:** unchanged from v23/v24/v25 (same build and SHA-256).

### Signing
- Phone Original is signed with a fresh key again; uninstall the previous modded Discord before installing this APK.

## v25 (2027-01-02)

### Auto Quests — all Quest types run together
- **Phone Original — `discord-original.apk`:** Auto Quests now starts every accepted Video, Play and Activity Quest at the same time instead of one quest at a time. The quest engine tracks a map of active runs, so disabling one quest type stops only runs of that type, disabling Auto Quests stops every run with terminal heartbeats, and the status row lists the active quest names.
- **PC Original — `discord-pc-original.exe` (24.3.0):** Auto Quests runs every pending Video, Play and Activity Quest concurrently from each scan. Quest status shows `Working on N quests: ...` with per-quest progress, and stopping/toggling off sends terminal heartbeats for all active heartbeat quests.
- **PC Rust — `discord-pc-rust.exe` (24.2.0):** the bundled Discord Mods plugin tracks all active quest runs at once, starts every pending quest per scan, and stops every run cleanly on toggle-off or plugin unload.
- **Browser extension — `tancrypt-auto-quest-1.9.5.zip`:** the type queues and concurrency caps were removed; every pending quest runs in parallel at the same time across Watch Video, Play Game, Play Activity, Stream and Achievement quests.
- **Phone Rust — `discord-rust.apk`:** unchanged from v23/v24 (same build and SHA-256).


## v24 (2027-01-02)

### PC Original — `discord-pc-original.exe`
- Fixed already-running Discord detection so the installer no longer opens Discord a second time.
- `--uninstall` now restores the stock `index.js` loader even if the `index.js.discord-orig` backup is missing, so Discord is never left with a broken loader.
- Translate default fallback fixed to `en`; the remaining Indonesian rate-limit message is now English.
- HypeSquad buttons in the Account tab are now gated by the HypeSquad feature toggle.
- Keep deleted messages no longer records duplicate edit-history entries.
- Send long messages now forces `POST` on the split-send request.
- Added Web (Chrome) / Console selector for Platform spoof in the Appearance tab.
- Dismissing the Do Not Disturb banner now clears its active flag so later banners show again.
- Auto Quests and Auto Badges fixed in real Electron Discord: the user token is captured from the gateway IDENTIFY payload, Discord API request Authorization headers, `localStorage` (`token` / `tokens`) and the webpack token getter, with a safe probe chunk id.
- All "Phone only" entries removed from the Features tab; the panel now lists only the 27 desktop features.
- Toggling any feature refreshes the panel in place, keeping the current scroll position.
- Fixed duplicated `completed` text in the quest status line.
- Runtime/launcher version bumped to 24.1.0.
- Feature options now open inside a collapsible `>` group on the feature row, like the phone version. Quests, Badges and every other feature with settings (font, themes, accent/highlight color, translate language, platform spoof mode, watched users, HypeSquad) keep their options inside the row instead of separate tabs or bottom sections; the panel now has Features and Info tabs.
- Runtime/launcher version bumped to 24.2.0.

### PC Rust — `discord-pc-rust.exe`
- Reply without pinging only clears `replied_user` and keeps existing `allowed_mentions` fields (`parse`, `roles`).
- Auto Badges restart now stops when both sub-toggles are off; plugin unload stops quests and badges fully.
- Console output uses a plain ASCII ellipsis.
- Hide typing indicator now intercepts `POST /channels/{id}/typing` instead of hooking gateway opcode 3 (`PRESENCE_UPDATE`), so typing is hidden without dropping presence updates.
- Auto Badges retries the initial science/launch events up to 3 times on failure and clears the error after a successful heartbeat.
- Account switches restart active quest/badge automation for the new user.
- Plugin/launcher version bumped to 24.1.0.

### Android — `discord-original.apk`, `discord-rust.apk`
- Unchanged from v23 (same builds and SHA-256).

### Documentation
- Release notes and README updated for v24.
- Added PowerShell uninstall steps for PC Original and PC Rust in README and release notes.

## v23 (2027-01-02)

### Phone Original — `discord-original.apk`
- Discord 351.11 - Stable with all 72 features including Auto Quests and Auto Badges.
- Fixed Quest Completer logging the account out: desktop Play/Activity quest heartbeats and application lookups use a separate desktop-bound token minted through Authentication Handoff instead of sending desktop headers on the mobile session token.
- If handoff is refused, desktop quest heartbeats are skipped instead of risking a 401 session revoke. Video quests and mobile Activity quests stay on the normal phone session with no desktop headers.

### Phone Rust — `discord-rust.apk`
- Official Discord Phoenix (Rust) Android client (`com.discord.phoenix`, arm64-v8a) with the account access gate patched and signed with a fresh RSA key.
- Stock Phoenix UI. The tancrypt plugin and Sunbird are not bundled: Sunbird's plugin loader is desktop-only.

### PC Original — `discord-pc-original.exe`
- Renamed from the old PC build to **Discord PC Original**; visible app branding is Discord / Discord PC Original throughout the panel, notifications and Info tab.
- New installer architecture: modifies the installed Electron Discord directly by backing up `modules\discord_desktop_core-1\discord_desktop_core\index.js` to `index.js.discord-orig` and installing the Discord PC Original loader and `discord_features.js`. Features now live directly inside Discord after install.
- The loader hooks Electron's `web-contents-created` event and injects the runtime into Discord pages; does not kill a running Discord and only launches it when not already running.
- Options added: `--discord PATH`, `--install-only` / `--no-launch`, `--status`, `--uninstall` (restores the original loader and deletes panel files), `--version`, `--help`.
- Panel now lists the full **72-feature catalog** with desktop-adapted controls and phone-only entries marked **Phone only**; 27 features are switchable on desktop. Auto Quests and Auto Badges remain in the Features tab with quest and badge options.
- Panel UI translated to English; default Translate target is `en`.
- Added the missing Jump to first message button; fixed its visibility toggle.

### PC Rust — `discord-pc-rust.exe`
- Renamed to **Discord PC Rust**; the Sunbird plugin is now **Discord Mods** (`plugins\discord-mods.js`) with English UI and toasts, default Translate target `en`, and `discord-mods` plugin settings key.
- Now bundles Sunbird (`sunbird.exe`), `phoenix.dll` (build `2026.12.31.0135-b0b1c56af`) and the plugin inside the executable via Node SEA assets.
- Extracts the bundled Sunbird runtime to `%LOCALAPPDATA%\Sunbird`, writes `version.txt` and `discord.txt` pointing at the Discord folder, prepares the plugin home at `%LOCALAPPDATA%\Discord\phoenix-mod`, and launches `sunbird.exe` with `PHOENIX_HOME`.
- Requires user-installed Discord Phoenix; Phoenix files are not modified.
- Options: `--prepare-only`, `--home DIR`, `--sunbird-dir DIR`, `--discord DIR`, `--version`, `--help`.

### Documentation
- README, CHANGELOG and release notes rewritten fully in English.
- README lists and explains all 72 features with benefits, including Auto Quests and Auto Badges.
- PC sections now describe the new installer, bundled Sunbird runtime, uninstall and prepare-only options.

## v22 (2027-01-01)

- Settings category and profile-bar shortcut now labeled **Features** (localized in all 29 languages); the tancrypt brand remains on About, links and credits.
- Same 72 features and behavior as v21.

## v21 (2027-01-01)

- Full brand scrub: the old brand name is gone from the runtime, native dex classes, asset paths (`assets/tancrypt/`), internal tokens and settings keys.
- Renamed the dex namespace to `app/tancrypt/*` across all 11 patched dex files; icon font is now `TancryptEmoji`.
- Build pipeline updated: `patch_bootstrap.cjs`, `patch_bundle.py`, `resign_apk.py`, `verify_fixed.py`, `audit_build.py` and the prelude global guard (`__tancryptPatches`).
- Legacy pre-rename data files (deleted messages, themes, icon packs, translations, logs, backups, accounts) still load at runtime.

## v20 (2027-01-01)

- About → App source now opens the GitHub repository page (`https://github.com/t4ncrypt/DiscordModify`) instead of a direct download.
- Updated the App source description in all 29 languages.

## v19 (2026-12-31)

- Repository renamed to `t4ncrypt/DiscordModify`; in-app links updated to match.
- Publish script now uploads assets while the release is a draft and publishes afterwards.

## v18 (2026-12-31)

- About → App source switched from MediaFire (dead link) to GitHub Releases.
- App source description updated in all 29 languages.

## v17 (2026-12-31)

- Fixed **Permanent** rotation option in **Switch games every** doing nothing: `badgesPermanent` is now part of the boot settings object inside the HBC98 prelude.
- Bundle patcher now retiles the prelude segment so settings changes reach the runtime that actually executes at boot.
- Audit now verifies the default key is present in the boot prelude.

## Earlier builds

- Added **Permanent** as the 4th option in `Switch games every` (Permanent / 10 / 15 / 30 min); removed the separate Permanent rotation toggle row.
- Fixed desktop handoff so Auto Badge requests do not log the account out; failures pause instead.
- Rebranded visible upstream strings to tancrypt across the app and all 29 languages.
