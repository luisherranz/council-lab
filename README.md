# Council

A council of AI models that deliberate until they agree on one document: a spec, a design doc, a code review, a decision.

It is a skill for a coding agent: you ask for a council, name the models that sit on it, and get back the document they agreed on.

## How it works

1. Each council member writes a document with their proposal, without seeing anyone else's.
2. Once everyone's done, the secretary merges the proposals into a single document. It combines the parts they agree on, keeps the points that only one member raised, and lists all the points they disagree on, with each member's version.
3. Each member reads the other proposals and reviews the joint document, saying what they think should be changed. This is still partly blind: they can't see each other's reviews until everyone has sent theirs.
4. From that point on, the members can talk to each other to discuss all the discrepancies, reading and sending messages through a small CLI. They're free to say whatever they want and run whatever checks they need. The document doesn't change while they talk.
5. When every member has said they have nothing left to add, the secretary updates the document with everything they agreed on, and notes what changed and what was removed. Only the secretary edits the document.
6. The members review the new version, blind again at first. If anyone objects, the discussion reopens and steps 4 and 5 repeat.
7. When everyone confirms a version without asking for changes, the secretary writes the clean final document, and everyone confirms that one too. Staying silent doesn't count as agreeing.

If they can't agree on a point, the majority position normally goes in, with the dissent recorded next to it.

We chose a CLI over sending messages directly because reading is pull rather than push, so new messages don't interrupt a member who is in the middle of something. Also because LLMs are much more likely to respond every time they receive a message, and here they often don't need to respond. They can work for a while, think carefully about what they want to say, run experiments, and finally send their message through the CLI.

The CLI, `bin/council`, also enforces the rules of the conversation, such as keeping the reviews hidden until everyone has sent theirs, and tells the secretary what to do next. It only looks at who has posted, read and confirmed, never at what a message says.

The secretary is the agent you're talking to. It starts the members, each in its own session, and keeps things moving: if a member has already finished their turn and new messages come in, it tells them to check the thread. But it stays neutral: it doesn't take sides, add its own opinions, or pass on what another member said.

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

If a member stops working, for example because its model ran out of quota, the council pauses. Ask the agent to continue it once the model is back.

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

## License

[GPL v3](LICENSE).
