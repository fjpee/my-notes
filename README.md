# RTXFjp's Utilities

A personal Windows desktop app for notes, organisation, Orion Drift tools and everyday utilities. This private repository contains the Neutralino resource archive, release manifest and build tooling.

**Current app version: 1.0.13**

Personal-use project. The release workflow rebuilds resources.neu and update.json.

## What's included

- **Notes and organisation:** folders, pinned notes, checklists, attachments, tags, reusable templates, Markdown export and safe note duplication.
- **Productivity:** command palette (`Ctrl+K`), writing statistics, search, backup export/import and local auto-save.
- **Appearance:** themes, colours and layout options.
- **Desktop utilities:** App Hub, update controls and backup tools.
- **Orion Control Centre:** fleet overview, station browser, player lookup, role management, analytics, activity history and saved favourites.
- **Scraprun controls:** manual Next course and Random controls. Automatic round-end course switching is not included because a reliable round-end event signal has not been verified.
- **Standalone Level Editor:** searchable Luau API reference, local script workspace, reusable snippets, script library, code copy/export and complete game-mode examples.

## Orion Drift Level Editor

The Level Editor area is a companion authoring/reference tool. It does not connect live to the Orion Drift editor, upload scripts into a level or execute code in VR. Export or copy the code into the actual Orion Drift Level Editor, connect the level objects and components, then test it in-game.

### LE Scripts library

The searchable library contains **81 reusable examples** across 12 categories:

Rounds, Player, Buttons, Ball, Scraprun, Teleporters, Cameras, Score, Events, Quests, World and Physical Builds.

Each entry includes a purpose, setup notes, code preview, copy action and one-click loading into the local Workspace. Reusable snippets are intentionally not wrapped in `BeginPlay()`; use them as building blocks in the appropriate script context.

### Game Modes

The Game Modes tab contains seven complete controllers: Checkpoint Rally, Hill Control, Button Rush, Survival Gauntlet, Switch Puzzle Escape, Disc Goal Match and Payload Escort.

Each complete Game Mode follows the same structure as the supplied working Main Script:

1. Declare typed component references at the top, for example `local Button: BP_PushButton = nil`.
2. Declare typed arrays and tables for multiple objects or player state, for example `local Zones: { PhysicalComponent } = {}`.
3. Keep helper functions such as door, score, checkpoint and player functions outside `BeginPlay()`.
4. Define one global `function BeginPlay()` as the game-mode start hook. The engine calls this when the mode begins; it initialises the mode and registers its event listeners using `.Listen(callback)`.

The full script is intended to be copied as one game-mode script, not pasted as separate snippets. `BeginPlay()` belongs in each complete game-mode controller, not every reusable library snippet.

### Physical object and component setup

Create the visible object in the Orion Drift Level Editor first, then add and assign the correct components:

- **Moving doors, lifts, bridges and payloads:** attach a `MovableComponent` to the object that must move. Set its pivot, starting position, travel direction and speed.
- **Player detection:** use a separate invisible box or sphere with a `PhysicalComponent`. Configure its collision as a trigger/overlap volume and assign it to the script reference.
- **Buttons and switches:** use a `BasicButtonComponent` or an `A2ReplicatedPushButtonActor`, depending on the example.
- **Timed modes:** add and assign a `GameTimeComponent`; durations are configured in milliseconds.
- **Disc goals:** assign the relevant `GoalComponent` objects and a `ScoreComponent`.
- **Spawns and team play:** assign the actual spawn components and set the team indexes to match the level.

The names such as `yourDoorMovableComponent` and `yourHillZonePhysicalComponent` are placeholders for references you must connect. Adjust positions, offsets, speeds, timer lengths, team indexes and collision settings for your own map. Examples that only log a contact or score do not secretly apply damage, teleport players or create physical objects.

## Updating the installed app

Use **Check for updates** in the installed app when the private-repository updater is configured. Keep any required GitHub credential read-only and local to the app; never commit or paste credentials into source files. Do not make this repository public to work around an updater problem.

The release workflow rebuilds `resources.neu`, verifies its archive integrity and updates `update.json`. It does **not** rebuild the Windows executable. Back up app data before replacing installed resources.

## Backups

Use **Export backup** before significant changes and store the exported file outside the app's installation folder. Use **Import backup** only when you intend to restore that data.

## Build and release process

- `resources.neu` is the packaged Neutralino resource archive.
- `update.json` contains the app version and current release notes.
- `tools/build_release.py` patches and rebuilds the archive, verifies archive entries and embedded version information, and validates inline JavaScript.
- `.github/workflows/build-release.yml` runs the builder, checks the manifest version against the builder version, and commits the rebuilt archive and manifest.

The app version and update manifest must stay in sync. Future patch updates should follow the `1.0.7`, `1.0.8`, `1.0.9` sequence unless a larger version change is deliberately needed.

## Privacy and credentials

Keep this repository private. Never commit API keys, service-role keys, passwords, personal access tokens or other secrets to the repository or packaged frontend resources. Use the narrowest read-only credential supported by the updater, and rotate any credential that has been exposed.
