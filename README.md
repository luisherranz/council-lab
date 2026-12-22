# Council

A council of AI models that deliberate until they agree on one document: a spec, a design doc, a code review, a decision.

It is a skill for a coding agent. The agent you talk to becomes the council's secretary: it starts one session per member, on the models you name, and writes the document. It decides nothing between the members.

1. **Openings.** Each member works out a complete position alone, without seeing the others.
2. **Merge.** The secretary merges the positions into one draft, with a map of where each part came from. Where the members differ it does not choose: it leaves the point open, with each version.
3. **Blind review.** Each member reviews the draft. Its first response stays hidden from the others until every member has responded.
4. **Conversation.** The members talk in a shared thread, run what they need to check, and change the draft through the secretary.
5. **Confirmation.** The council ends when every member has explicitly confirmed the document. Silence is not agreement.

The skill comes with a small program, `bin/council`. It holds the thread the members talk in, enforces its rules, and tells the secretary what to do next from who has posted, read and confirmed. It never reads what a message says.

## Requirements

- A coding agent that loads skills, starts subagents in the background on the models you name, and can prompt a subagent again after it stops.
  - [OpenCode](https://opencode.ai) seats models of any provider you have configured. The skill has been run there.
  - [Claude Code](https://code.claude.com) documents all of this, for Claude models only. The skill has not been run there yet.
- Permissions that let the members run commands and write files without asking: a member that waits for an approval holds up the council.
- Python 3, on macOS or Linux.

## Install

Clone the repository into your agent's skills folder. For OpenCode:

```
git clone https://github.com/luisherranz/council-lab ~/.config/opencode/skills/council
```

For Claude Code, clone it into `~/.claude/skills/council`. Update it with `git pull`.

## Use

Ask your agent for a council and name the models:

> Convene a council of Opus, GPT and Gemini to review this branch.

> Have a council of two Sonnets and one Opus write the spec for this issue.

A council has two members or more, and a model can sit more than once. The agent writes the mandate with you, starts the members, and reports the document when they have all confirmed it.

`mandates/` has a mandate to start from for a spec, a review and a decision.

The council's folder holds:

| Path | What it is |
|---|---|
| `final.md` | The document |
| `merge-map.md` | Where each part came from and what each revision removed |
| `thread/` | The discussion, one file per message |
| `work/<seat>/` | Each member's opening position and evidence |

## What to expect

A council of three strong models on a real spec or review takes about an hour.

From twelve councils of the same three models, each from a different provider: eight on specs and two on code reviews of real changes, and two on an open brainstorm.

- **It corrects a member that is alone in an error.** A model that approved a defective change changed its verdict when the other two showed their reproductions.
- **It usually keeps what only one member found.** Some details still get lost on the way without anyone noticing, and in a review the other members rarely check the minor points that only one of them raised.
- **It does not find what no member brought.** The document is as good as the opening positions: members that start from the same mistake keep it.
- **Two councils on the same mandate differ.** When a document matters, read the dissents and the map, not only the result.
- **It settles.** A council ends in one position also when the mandate lets disagreements stand, so it suits documents that decide and not open exploration.

In those councils the secretary was a separate session, not the agent you talk to. The council as it works here has only been tried on a small task, and councils of other sizes have not been measured.

## Cautions

- **The members work unattended.** "Write only in your work folder" is an instruction to them, not a barrier. Run a council where you would let an unattended agent work.
- **Members run the software.** Each member may start its own test environment at the same time, and may leave containers or servers running when the council ends.
- **Isolation is by instruction too.** The thread commands keep a member from reading the others too early; nothing stops it from opening their files directly.
- **The secretary knows your conversation.** It is told to add nothing of its own and to mark every sentence it words, and the members check its draft against their own documents. Read the map when you want to see what it did.
