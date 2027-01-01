# Changelog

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
- Rebranded visible Venus strings to tancrypt across the app and all 29 languages.
