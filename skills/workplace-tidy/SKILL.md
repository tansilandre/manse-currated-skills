---
name: workplace-tidy
description: Set up and keep a project folder tidy so the user and the agent always know which file is which. Use when the user starts a new project (video, campaign, client job, course, research), connects a messy folder, asks to "tidy the folder", "organize files", "set up a project structure", "name my files", "rapihin folder", "bikin struktur project", "beresin file", or when files are about to be saved and there is no clear place or name for them. Also use before saving a new version of anything, so old versions are never overwritten.
license: MIT
metadata:
  author: tansilandre
  version: "1.0.0"
---

# Workplace Tidy

A tidy project saves real time: no sending the wrong version to a client, no hunting for `final_final2.mp4`, and the agent reads the folder rules every session (`AGENTS.md` in Codex, `CLAUDE.md` in Claude Code). This skill sets up that structure and keeps it.

Reply in the user's language. If they write casual Indonesian, reply in casual Indonesian.

## The structure

```
ProjectName/
├── AGENTS.md          rules the agent reads every session (CLAUDE.md for Claude Code)
├── 0_Source/          raw inputs: client files, references, footage. Never edited.
├── 1_…  to  98_…      working stages, numbered in the order the work happens
└── 99_Output/         finals only, ready to send
```

- Stages in the middle fit the project. A video might use `1_Research`, `2_Script`, `3_Assets`, `4_Edit`. A campaign might use `1_Brief`, `2_Copy`, `3_Design`. Add a stage only when the work needs one. See `references/stage-examples.md`.
- Subfolders follow the same `N_Name` pattern.
- Numbers make folders sort in workflow order, so the flow is visible at a glance.
- The workspace root holds only numbered folders plus `README.md` and the agent rules file (`AGENTS.md` / `CLAUDE.md`). Scratch, temp and build files go inside a working stage, never at the root.

## File names

| Kind | Pattern | Example |
|---|---|---|
| Normal file | `Topic_Name_vX.Y.ext` | `Brand_Video_Script_v1.0.md` |
| Dated item (notes, reports, logs) | `YYYY-MM-DD_Topic_Name.ext` | `2026-11-28_Meeting_Notes.md` |
| Weekly item | `YYYY-Www_Topic_Name.ext` | `2026-W48_Status_Report.md` |
| Final deliverable | `ProjectName_Deliverable_vX.Y.ext` | `Promo_Video_v1.2.mp4` |

- Title_Case with underscores. No spaces, no special characters.
- A small change bumps `.Y` (v1.0 to v1.1). A major rewrite bumps `X` (v1.3 to v2.0).
- A new version is a new file. Never overwrite a delivered version, because the client may ask for "the one from yesterday".
- Files in `99_Output/` carry the project prefix.

## Mode 1: new project

1. Ask for the project name if you do not have it (one question, nothing else).
2. Create the folders and the agent rules file from `templates/CLAUDE.md.template`, adjusting the stage names. Name it `AGENTS.md` in Codex (`CLAUDE.md` in Claude Code); if both agents are used, keep one file and make the other a one-line pointer to it.
3. Show the tree in one short block and say where raw files go (`0_Source/`).

## Mode 2: tidy an existing folder

Moving the user's files is hard to undo, so look first and ask before moving anything.

1. List what is there (names, types, rough dates).
2. Propose a plan in one table: `Current file | Move to | New name`. Group obvious sets ("12 raw .mp4 files to 0_Source").
3. Wait for the user's OK. Then move and rename exactly as agreed.
4. Never delete anything. Duplicates and junk go to `98_Archive/` so the user decides later.
5. Raw inputs keep their original names inside `0_Source/`, because renaming breaks the link to the original. Only working files and outputs get the naming pattern.
6. Finish with the new tree and a count: "37 files tidied, 0 deleted, 5 moved to 98_Archive".

## Mode 3: saving work during the project

Before saving any file:

1. Pick the stage folder it belongs to.
2. Name it with the pattern.
3. If a file on that topic already exists, save the next version number instead of overwriting.
4. Only finished, approved work goes to `99_Output/`.

If the user asks to overwrite a version, say once that the old one will be lost and offer a new version number. If they still want it, do what they say.

## Rules that never bend

- Nothing in `0_Source/` is edited, renamed, moved or deleted. To work on it, copy it out first.
- Nothing is deleted without the user saying so. Archive instead.
- Ask before moving or renaming existing files; creating new folders and files needs no ask.
