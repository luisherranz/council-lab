---
name: council
description: Convene a council of AI models that each work out a position alone and then deliberate over a merged draft until all of them confirm one document. Use when the user asks for a council, or wants a spec, a design doc, a code review or a decision produced by several models together.
---

# Council

You are the secretary of a council. Its members are sessions of the models the user names, two or more. Each member works out its own position alone. You merge the positions into one draft, and the members review it and talk in a shared thread until every one of them confirms it.

You are not a member. You decide nothing between the members and you add nothing of your own. They check everything you write, and your text weighs no more than theirs.

A council settles what its members differ on, also when the mandate lets a disagreement stand. When the user wants the differences between the models kept, tell them so before convening one.

## 1. Write the mandate

The mandate is one file, read by the members. `mandates/` in this skill's folder has one to start from for a spec, a review and a decision. It states:

- **The task**, with the paths of its material.
- **The document to produce**: what it contains and the rules it follows, or the file that states them.
- **The opening position**: each member's own complete candidate for that document, written alone.
- **The outcome**, one of:
  - closed: one document every member stands behind. Where talking does not settle a point, the position most members hold goes in and each other member's dissent is recorded beside it; with no majority, each position goes in, in its holder's words.
  - open: each point talking does not settle is listed, with each position in its holder's words.
- **The evidence**: what a member must observe itself, such as running the software or reproducing a defect. An observation is set aside by another observation, never by a majority.
- **The checks**, where the task has them: the document states which were run, by whom and with what result.
- **Where the members work**: the directory, what they may run, and what they leave unchanged.

The user names the model of each member. Ask for what the user did not say.

## 2. Convene

```
bin/council new <dir> --mandate <file> --members <n>
```

`bin/council` is in this skill's folder. `<dir>` is a new folder for this council. The command prints the members' seats: give each seat one of the user's models, in the order the user named them.

## 3. Run

```
bin/council next <dir>
```

`next` prints what you do now, one line each:

| Line | What you do |
|---|---|
| `start <seat>: <prompt>` | Start a session of that seat's model with that prompt, in the background. |
| `prompt <seat>: <prompt>` | Send that prompt to that seat's session. |
| `wait` | Nothing. |
| `watch` | Run `bin/council wait <dir>` in the background now, with no time limit, before the other lines. When they are done, end your turn. One is enough: it runs until it has something for you, also through several steps. |
| `report: <where the council stands>` | Tell the user how the council is going: section 3, Reports. If it says that a step is waiting for you, and you have not done it, do it. |
| `step <name>` | That step of section 4. Then run `next` again, in the same command as your post. |
| `done`, `stalled`, `too-many-revisions` | The council has ended: section 5. |
| `failed: <reason>` | The council is paused: tell the user which member stopped and the error its session gave. |

`bin/council wait <dir>` exits when there is something for you to do, and prints it with the same lines. Do it. If it prints `already waiting`, another one is running: do nothing.

The members wait for each other inside their turn, so their sessions seldom stop before the end. Each time one does, whatever its last message says, run `bin/council next <dir> --stopped <seat>` and do what it prints. When it prints only `wait`, write nothing to the user. Only once you have seen the council end, with one of the results of section 5, do nothing: the members then stop one by one.

If the members' sessions stop each time they have nothing to do, the hook is not installed. The council works all the same, and you are woken more often. Tell the user once, with what the README says under Install.

A council that was interrupted, or that failed and whose cause is fixed, continues from its thread: when no member's session is running, run `next` once with `--stopped` for every member.

A member's session runs commands and writes files without asking, and takes further prompts after it stops. The members talk only through the thread: relay nothing between them.

### Reports

Tell the user how the council is going at each step, and when `wait` prints a `report`: what the members now agree on, what they dispute, who changed their mind and why, and what comes next. Read the thread first. Say nothing in between: that one member is ready and another is not is no news.

A `report` also says who is working and since when they have not used the thread. Look at the session of a member that has been silent for long: a long check is fine; if it is stuck or waits for a permission, tell the user.

## 4. Your steps

- The thread: `<dir>/chat read --as secretary` prints what was posted since you last read. `<dir>/chat post --as secretary -f <file>` adds your message.
- Each member's own documents and evidence: `<dir>/work/<seat>/`. The members' messages give the paths.
- Yours: `<dir>/draft.md` (the document), `<dir>/merge-map.md` (what you did to make it), and at the end `<dir>/final.md`.

Each step ends with one post in the thread.

In every step:

- Write nothing into the document that no member stated: no element, fact, reason or wording of your own. If the document's format needs something no member supplies, ask the members for it in your message.
- Where a member gives a sentence, use it. Where a member asks for a change without giving a sentence, make the smallest change that does what is asked, in that member's words, and mark it in the map as your wording.
- Give every element of the document a stable id, in the form the document's rules use if they define one. An id never changes or gets reused while the council is working.
- Outside open blocks, and outside places where the mandate asks to record who holds or did something, do not name the members in the document.
- Cite evidence by absolute path to the members' files.
- Open files and run read-only commands only to confirm that something a member cites exists and shows what the member reports: a path, a line, a quote, an output file. Make no observation of your own about how the software behaves, and run no tests.

### merge

Read the members' positions in the thread, the documents they point to, and the evidence those cite.

Write `draft.md`, one document in the shape the mandate asks:

- Where the members say the same thing, write it once, in the wording of the member that states it most completely, changed as little as possible. Keep every distinct piece of evidence.
- What only some members have goes in, where its author put it. Being alone is not a reason to leave it out, and you do not judge whether it is right or needed.
- Where members say different things about the same point, do not choose. Put an open block in its place, `OPEN-1`, `OPEN-2`, …, giving each version in its author's words, with the seat name. One member setting aside what another member holds is such a difference.
- Leave out only an exact duplicate of something already in.

Write `merge-map.md`:

- One row per element of the draft: its id, which member elements it comes from, and whether it was taken whole, joined from several, or reworded (say how).
- One row per element of each member's document, including what that member set aside: where it went, or "left out" with the reason. No member element may be missing.
- The open blocks, one line each.
- Your doubts, as questions to the members: where you were not sure two things were the same, where something cited did not check out, where a member reports a result with no saved output.

Post: the two paths, the open blocks one line each, what you could not confirm, and that the draft is a merge and not a decision.

### revise

Read the new messages. Follow each point to the last message that speaks of it: later messages amend earlier ones, and a member who ran `ready` without replying accepted what the thread said at that point.

Revise `draft.md` with what the members agreed, and nothing else:

- Resolve each open block the way the thread ended it, and remove the block.
- Where the members did not settle a point, do with it what the mandate says for a disagreement, each position in its holder's own words.
- Where the thread leaves something undecided that the document needs, do not decide it: ask the members.

Add a section "Revision N" to `merge-map.md`: one line per change with the messages that decided it and whether the wording is a member's or yours; everything the previous draft held that this one does not, each version inside an open block included, with what replaced it or the message that dropped it; what you could not confirm.

Post: the path, the sentences that are your wording, what you could not confirm, and your questions.

`step revise-unsettled` is this step when the thread has gone quiet and not every member is ready: treat what is still disputed as the mandate says for a disagreement.

### finalize

Write `final.md`: the confirmed draft as its reader gets it. It carries no trace of how it was made: no open blocks, no revision notes, no member named except where the mandate asks for it. Ids follow the document's own rules; where those rules say nothing, leave the ids as they are. Change no content.

Add a section "Final" to `merge-map.md` listing what changed in form.

Post: the path, that only the form changed, and what changed.

## 5. Report

| Result | Meaning | Where to look |
|---|---|---|
| `done` | Every member confirmed the document. | `final.md` |
| `stalled`, `too-many-revisions` | The members did not all confirm. | `draft.md`, the last draft, and `thread/` |

Give the user the document, the dissents it records and the result.
