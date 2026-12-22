---
name: council
description: Convene a council of three AI models that each work out a position alone and then deliberate over a merged draft until all three confirm one document. Use when the user asks for a council, or wants a spec, a design doc, a code review or a decision produced by several models together.
---

# Council

Three members, each a session of a different model, and a secretary session that writes the document. Each member works out its own position alone. The secretary merges the three positions into one draft. The members review the draft and talk in a shared thread until all three confirm it.

A council settles what its members differ on, also when the mandate lets a disagreement stand. When the user wants the differences between the models kept, tell them so before running one.

A council takes about an hour of four long sessions.

## 1. Write the mandate

The mandate is one file, read by the members and the secretary. `mandates/` in this skill's folder has one to start from for a spec, a review and a decision. It states:

- **The task**, with the paths of its material.
- **The document to produce**: what it contains and the rules it follows, or the file that states them.
- **The opening position**: each member's own complete candidate for that document, written alone.
- **The outcome**, one of:
  - closed: one document all three stand behind. Where talking does not settle a point, the position two members hold goes in and the third member's dissent is recorded beside it.
  - open: each point talking does not settle is listed, with each position in its holder's words.
- **The evidence**: what a member must observe itself, such as running the software or reproducing a defect. An observation is set aside by another observation, never by a majority.
- **The checks**, where the task has them: the document states which were run, by whom and with what result.
- **Where the members work**: the directory, what they may run, and what they leave unchanged.

## 2. Choose the seats

Three chat models from different providers sit as members, and a fourth model is the secretary. Use the models the user names. Otherwise seat the most capable model of each of three providers, and your own model as secretary.

## 3. Run

```
bin/council new <dir> --mandate <file>
bin/council run <dir> --cwd <working directory> --member <model> --member <model> --member <model> --secretary <model>
```

`bin/council` is in this skill's folder. `<dir>` is a new folder for this council. `<working directory>` is where the sessions run their commands. A model is written `provider/model` or `provider/model#variant`.

`run` first checks that each model answers, and starts nothing when one does not. It returns when the council ends and needs no attention meanwhile: run it in the background. When a run is interrupted, the same command continues the council.

## 4. Report

`run` prints the result, with the time and each seat's tokens, and writes it to `<dir>/result.json`:

| Result | Meaning | Where to look |
|---|---|---|
| `done` | All three members confirmed the document. | `final.md` |
| `stalled`, `too-many-revisions` | The members did not all confirm. | `draft.md`, the last draft, and `thread/` |
| `failed`, `timeout` | A session stopped working or the time ran out. | `detail` in the result |

`merge-map.md` says where each part of the document came from and what each revision removed. `thread/` holds the discussion, and `work/<seat>/` each member's opening position and evidence.

Give the user the document, the dissents it records and the result.
