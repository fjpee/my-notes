# RTXFjp's Utilities

A personal Windows desktop app for notes, organisation and everyday utilities. This private repository contains the Neutralino resource archive, release manifest and build tooling.

**Current app version: 3.7.0**

This is a personal-use project, not a public software release.

## What's included

- **Notes and organisation:** create and edit notes, organise them with folders, pin important notes, use checklists and keep attachments with notes.
- **Search and navigation:** search notes and move between notes and app tools.
- **Productivity tools:** command palette (`Ctrl+K`), reusable note templates, tags, Markdown export, note duplication and writing statistics.
- **Appearance:** Neon, Cyber, Terminal, Ocean, Soft and OLED themes, plus Standard, Top bar, Editor focus and Board layouts.
- **Desktop utilities:** App Hub, update controls, and backup export/import.
- **Orion Control Centre:** fleet overview, station browser, player lookup, role management and grouped station tools.
- **Scraprun:** manual Next course and Random controls.

## Version 3.7.0

This release carries forward the 3.5.0 Orion dashboard and 3.4.0 productivity improvements, and updates the release builder and manifest handling for the current app version.

The Orion Control Centre includes:
- Fleet overview with online/offline station totals and player counts.
- Searchable station browser with online/offline filtering and station details.
- Player lookup and existing individual/bulk role management.
- Grouped station tools for host status, whitelist, weekly structures, Scraprun, saved strings, organizers, rotation and station JSON.

Some dashboard areas shown in the reference dashboard (including Events, Server Events and Moderation) are not connected because verified API routes have not been established. Scraprun course changes remain manual; automatic round-end switching is not claimed because a reliable round-end event signal has not been verified.

The Control Centre custom-name option is not included in this release.

## Updating the installed app

Use **Check for updates** in the installed app if the updater is configured for your private repository. A private repository requires an authorised, read-only GitHub credential; never use a service-role key or a token with write access for app updates. Do not paste credentials into source files, commits, issues or chat.

The release workflow rebuilds `resources.neu` and updates `update.json`; it does **not** rebuild the Windows executable. Back up your data before replacing app resources. If the in-app updater cannot access the private release, use the repository's authenticated release/download process rather than making the repository public.

## Backups

Use **Export backup** before significant changes and store the exported file outside the app's installation folder. Use **Import backup** only when you intend to restore that data.

## Build and release process

- `resources.neu` is the packaged Neutralino resource archive.
- `update.json` contains the app version and release notes.
- `tools/build_release.py` patches and rebuilds the archive, verifies archive entries and embedded version information, and validates inline JavaScript.
- `.github/workflows/build-release.yml` runs on relevant builder/workflow changes or by manual dispatch. It checks Python syntax, runs the builder, verifies the release manifest and commits the rebuilt archive and manifest together.

Keep the embedded app version and manifest version in sync. The workflow intentionally does not claim to build or replace the Windows executable.

## Privacy and credentials

Keep this repository private. Never commit API keys, service-role keys, passwords, personal access tokens or other secrets to the repository or packaged frontend resources. Use the narrowest read-only credential supported by the updater, and rotate any credential that has been exposed in chat, issues, commits or files.
