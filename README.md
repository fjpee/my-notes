# RTXFjp's Utilities

A personal Windows desktop app built around notes, organisation and small everyday utilities. This repository holds the app's Neutralino resources archive and the metadata used by its in-app updater.

**Current version: 3.5.0**

This is a personal-use project, not a public software release.

## What's in the app

- **Notes:** write and edit notes, organise them into folders, pin important notes, use checklists and keep attachments with a note.
- **Find things quickly:** search notes and jump between notes and tools.
- **Appearance:** Neon, Cyber, Terminal, Ocean, Soft and OLED themes, with Standard, Top bar, Editor focus and Board layouts.
- **Desktop utilities:** App Hub, update controls, and backup export/import.
- **Other tools:** Roles quick-add for Player and Staff, plus Scraprun Next course and Random actions.
- **Orion Control Centre:** live fleet overview, station browser, player lookup, role management, and quick access to station controls.

## Version 3.5.0

The Orion Control Centre update gives the existing Creator Events tools a simpler, fleet-first layout:

- **Fleet overview:** online/offline station totals and current player counts.
- **Station browser:** search stations, filter online/offline, inspect region/build/player information, and select an online station to edit its configuration.
- **Player lookup:** find fleet players and send a result into role management.
- **Role management:** retain the existing single-player and bulk grant/revoke tools.
- **Station tools:** group host status, whitelist controls, weekly structures, Scraprun, saved strings, organizer strings, rotation, and raw station JSON in one place.
- **Credential handling:** Orion API keys are held in memory for the current app session and are not written to browser local storage. Re-enter the key after restarting the app.

The screenshots also show Events, Server Events, and Moderation pages. Those sections are not yet connected in this build because the repository does not contain verified API routes for those operations; the app does not fake those results or actions.

## Version 3.4.0

The 3.4.0 personal productivity update adds:

- **Command palette:** press `Ctrl+K` to search notes, create notes from templates, or launch common app actions.
- **Templates:** meeting notes, daily journal, project plan, task list and idea.
- **Tags:** add comma-separated tags to notes; tags appear on note cards and are included in note search.
- **Markdown export:** export the currently open note as a portable `.md` file.
- **Duplicate note:** make a separate copy of the current note. Attachments remain on the original to avoid creating accidental duplicate files.
- **Writing information:** word count, character count and estimated reading time, plus a clearer auto-save status.
- **Top bar fix:** the desktop utility footer is no longer hidden by the Top bar layout.

## Updating the installed app

1. Open the app and use **Check for updates**.
2. Let the app finish downloading and applying the update before reopening it.
3. Export a backup before major updates as a precaution.

If the in-app updater is unavailable, close the app, keep a backup of the existing `resources.neu`, then replace it with the current `resources.neu` from this repository. The Windows executable is not rebuilt by the resources-only release workflow; do not replace the EXE unless a separate EXE build is provided.

## Backups

Use the app's **Export backup** action before significant changes. Keep the exported backup somewhere outside the app's installation folder. Use **Import backup** only when you intend to restore that data.

## How releases are built

- `resources.neu` is the packaged app resource archive.
- `update.json` is the version and release-notes manifest checked by the app updater.
- `tools/build_release.py` applies the release changes, rebuilds the archive, verifies archive entry integrity, checks the embedded version, and validates inline JavaScript syntax.
- `.github/workflows/build-release.yml` runs the build on relevant pushes or when manually started from GitHub Actions. It commits the rebuilt `resources.neu` and matching `update.json` together.

Keep the embedded app version and `update.json` version in sync. Do not upload a loose HTML file as a substitute for rebuilding `resources.neu`.

## Privacy and credentials

Never commit API keys, service-role keys, passwords, or other secrets to this repository or to the app's frontend resources. Use a secure local configuration or environment variable for credentials. Rotate any credential that has been pasted into a chat, issue, commit, or public file.
