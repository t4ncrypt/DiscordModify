# Changelog

## v23 (2027-01-01)

- Fixed Quest Completer logging the account out: desktop Play/Activity quest heartbeats (and application lookups) now use a separate desktop-bound token minted through Authentication Handoff instead of sending desktop headers on the mobile session token.
- If handoff is refused, desktop quest heartbeats are skipped instead of risking a 401 session revoke. Video quests and mobile Activity quests stay on the normal phone session with no desktop headers.
- Same 72 features as v22.
- Added **Phone Rust** build: `discord-rust.apk`, the official Discord Phoenix (Rust) Android client (`com.discord.phoenix`, arm64-v8a) patched with DiscordPhoenixPatcher (account access gate removed) and signed with a fresh key. Stock Phoenix UI: no tancrypt feature plugin (Sunbird is desktop-only).
- Added **PC Original** build: `tancrypt-pc-original.exe`, a standalone launcher that attaches the tancrypt runtime to the installed Discord desktop client without modifying Discord files. The PC panel includes **Complete Quests automatically** (video, Play, Activity) and **Complete badges automatically** (game time, unique games, cycle interval, games at once, Permanent).
- Added **PC Rust** build: `tancrypt-pc-rust.exe`, a Sunbird plugin launcher for Discord Phoenix with Auto Quests, Auto Badges, message tools, custom CSS and custom font.
- Phone Original APK is now published as `discord-original.apk` (same build as the earlier v23 `discord.apk`).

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
