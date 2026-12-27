// Holds the result of a council member's `chat wait` until there is something for it to read.
// What to wait for, and for how long, is in `bin/council hook`.
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const COUNCIL = fileURLToPath(new URL("../bin/council", import.meta.url));
const MARK = "[council-wait ";

export default {
  id: "council",
  setup: async (ctx) => {
    const holding = new Map(); // session -> the process that waits for it

    const wait = (text, session) =>
      new Promise((resolve) => {
        const child = spawn("python3", [COUNCIL, "hook"], { stdio: ["pipe", "pipe", "ignore"] });
        let out = "";
        holding.set(session, child);
        child.stdout.on("data", (chunk) => (out += chunk));
        child.stdin.on("error", () => {});
        child.on("error", () => resolve(text));
        child.on("close", () => {
          if (holding.get(session) === child) holding.delete(session);
          try {
            resolve(JSON.parse(out).hookSpecificOutput.updatedToolOutput.stdout);
          } catch {
            resolve(text); // nothing to hand over: the member reads that it can end its turn
          }
        });
        child.stdin.end(JSON.stringify({ tool_response: { stdout: text } }));
      });

    const hook = await ctx.tool.hook("execute.after", async (event) => {
      if (event.tool !== "shell" || event.status !== "completed" || !Array.isArray(event.result?.content)) return;
      const at = event.result.content.findIndex((part) => part.type === "text" && part.text.includes(MARK));
      if (at < 0) return;
      const text = await wait(event.result.content[at].text, event.sessionID);
      event.result = {
        ...event.result,
        content: event.result.content.map((part, i) => (i === at ? { ...part, text } : part)),
      };
    });

    const stop = new AbortController();
    void (async () => {
      const events = ctx.event.subscribe({ signal: stop.signal, types: ["session.execution.interrupted"] });
      for await (const event of events) holding.get(event.data?.sessionID)?.kill();
    })().catch(() => {});

    return async () => {
      stop.abort();
      for (const child of holding.values()) child.kill();
      await hook.dispose();
    };
  },
};
