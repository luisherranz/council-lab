# Council

A council of three AI models that deliberate until they agree on one document: a spec, a design doc, a code review, a decision.

Each member is a session of a different model. A fourth session, the secretary, writes the document and decides nothing.

1. **Openings.** Each member works out a complete position alone, without seeing the others.
2. **Merge.** The secretary merges the three positions into one draft, with a map of where each part came from. Where the members differ it does not choose: it leaves the point open, with each version.
3. **Blind review.** Each member reviews the draft. Its first response stays hidden from the others until all three have responded.
4. **Conversation.** The members talk in a shared thread, run what they need to check, and change the draft through the secretary.
5. **Confirmation.** The council ends when all three members have explicitly confirmed the document. Silence is not agreement.

## Requirements

- [OpenCode](https://opencode.ai), with access to three chat models from different providers and one more for the secretary.
- Python 3, on macOS or Linux.

## Install

```
git clone https://github.com/luisherranz/council-lab ~/.config/opencode/skills/council
```

OpenCode finds the skill there. Update it with `git pull`.

## Use

Ask your agent for a council: "convene a council to review this branch", "have a council write the spec for this issue". The agent writes the mandate, picks the models, runs the council in the background and reports the document.

Or run it yourself:

```
bin/council new <dir> --mandate <file>
bin/council run <dir> --cwd <working directory> --member <model> --member <model> --member <model> --secretary <model>
```

`mandates/` has a mandate to start from for a spec, a review and a decision. `<dir>` is a new folder for this council; when it ends it holds:

| Path | What it is |
|---|---|
| `final.md` | The document |
| `merge-map.md` | Where each part came from and what each revision removed |
| `thread/` | The discussion, one file per message |
| `work/<seat>/` | Each member's opening position and evidence |
| `result.json` | The result, the time and each seat's tokens |

A run that is interrupted continues with the same `run` command.

## What to expect

A council takes about an hour and four long sessions.

From twelve councils on real specs, reviews and design documents:

- **It corrects a member that is alone in an error.** A model that approved a defective change changed its verdict when the other two showed their reproductions.
- **It keeps what only one member found.**
- **It does not find what no member brought.** The document is as good as the three opening positions: three models that start from the same mistake keep it.
- **Two councils on the same mandate differ.** When a document matters, read the dissents and the map, not only the result.
- **It settles.** A council ends in one position also when the mandate lets disagreements stand, so it suits documents that decide and not open exploration.

## Cautions

- **The sessions run with automatic approval.** "Write only in your work folder" is an instruction to the members, not a barrier. Run a council where you would let an unattended agent work.
- **Members run the software.** Three members may start three test environments at once, and may leave containers or servers running when the council ends.
- **Isolation is by instruction too.** The thread commands keep a member from reading the others too early; nothing stops it from opening their files directly.
