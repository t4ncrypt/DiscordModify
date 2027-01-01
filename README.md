# DiscordModify (tancrypt)

Modded Discord Android APK (Discord 351.11 - Stable) with the tancrypt runtime, Auto Badge, and a direct build pipeline. No Morphe needed to install the published APK.

[**Download latest APK**](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord.apk) · [Releases](https://github.com/t4ncrypt/DiscordModify/releases) · [Changes](CHANGELOG.md)

**Works with:** Discord **351.11 - Stable** base APK. The installed app keeps the **Discord** label and package (`com.discord`), with every in-app patch branded **tancrypt**.

## Install

1. Download `discord.apk` from [Releases](https://github.com/t4ncrypt/DiscordModify/releases/latest/download/discord.apk).
2. Uninstall any older tancrypt build first — every build gets a fresh RSA key, so Android refuses to update over it.
3. Install the APK and open **Discord Settings → tancrypt**.

The link inside the app (**About → App source**) opens this repository.

## Features

- **Auto Badge** – rotate games automatically. `Switch games every` offers 10 / 15 / 30 minutes and **Permanent** (same games forever, no timed switching).
- **Desktop handoff fix** – badge requests no longer log the account out; failures pause instead.
- **tancrypt branding** – every user-visible brand string is tancrypt, in all 29 languages.
- **Everything else from the tancrypt runtime**, bundled directly into the APK.

## Repository layout

| Path | What it is |
| --- | --- |
| `patch_bootstrap.cjs` | Node script that rebuilds `core.fixed.js`, `code_b.fixed.js` and `tancrypt/bootstrap.fixed.js` from the source runtime chunks and applies every tancrypt patch |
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

Publish a new release:

```bash
mkdir -p dist
cp "Discord_351.11 - Stable.fixed.apk" dist/discord.apk
GITHUB_TOKEN=<token> NO_PROXY=* python publish_github.py v21 "notes"
```

`publish_github.py` creates the release as a draft, uploads `discord.apk`, and only then publishes it, so the `releases/latest/download/discord.apk` link never points at a missing asset.

## Credits & license

Based on [Venus Patches](https://github.com/VenusIsJaded/Venus-Patches) by VenusIsJaded (GPL-3.0). Licensed under GPL-3.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
