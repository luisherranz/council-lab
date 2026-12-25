"""python3 -m unittest discover test   (starts no model)"""
import json
import os
import subprocess
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COUNCIL = os.path.join(ROOT, "bin", "council")
HOOK = os.path.join(ROOT, "hooks", "wait.sh")
END = "End your turn"


class Council(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(os.path.realpath(self.tmp.name), "a council")
        mandate = os.path.join(self.tmp.name, "mandate.md")
        with open(mandate, "w") as f:
            f.write("Decide.\n")
        self.run_council("new", self.dir, "--mandate", mandate, "--members", "2")
        self.children = []

    def tearDown(self):
        for child in self.children:
            if child.poll() is None:
                child.kill()
            child.communicate()
        self.tmp.cleanup()

    def run_council(self, *args, ok=True):
        done = subprocess.run(["python3", COUNCIL, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        return (done.stdout + done.stderr).strip()

    def chat(self, seat, command, *text, ok=True):
        return self.run_council("chat", "--dir", self.dir, command, "--as", seat, *text, ok=ok)

    def next(self, *stopped):
        """What `next` prints, without the line that asks for `council wait`."""
        out = self.run_council("next", self.dir, *[a for s in stopped for a in ("--stopped", s)])
        return [line for line in out.splitlines() if line != "watch"]

    def state(self):
        with open(os.path.join(self.dir, "state.json")) as f:
            return json.load(f)

    def spawn(self, *command, stdin=None):
        child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.children.append(child)
        if stdin is not None:
            child.stdin.write(stdin)
        child.stdin.close()
        child.stdin = None
        return child

    def hook(self, printed):
        return self.spawn("sh", HOOK, stdin=json.dumps({"tool_name": "Bash", "tool_response": {
            "stdout": printed, "stderr": "", "interrupted": False}}))

    def hold(self, seat):
        """The seat runs `wait` with the hook installed, and there is nothing to read."""
        printed = self.chat(seat, "wait")
        self.assertIn(END, printed)
        child = self.hook(printed)
        self.until(lambda: (self.state()[seat].get("wait") or {}).get("pid"))
        return child

    def until(self, check, seconds=8):
        end = time.time() + seconds
        while not check():
            self.assertLess(time.time(), end, "timed out")
            time.sleep(0.1)

    def given(self, child):
        """What the member reads when its hold ends."""
        out, _ = child.communicate(timeout=8)
        return json.loads(out)["hookSpecificOutput"]["updatedToolOutput"]["stdout"] if out else None

    def positions(self):
        self.next()
        for seat in ("alder", "birch"):
            self.chat(seat, "post", "position of " + seat)

    def merged(self):
        """Both members hold a `wait` that ends with the merged draft, and have read it."""
        self.positions()
        holds = [self.hold("alder"), self.hold("birch")]
        self.assertEqual(self.next(), ["step merge"])
        self.chat("secretary", "read")
        self.chat("secretary", "post", "draft 1")
        for child in holds:
            self.assertIn("draft 1", self.given(child))

    def test_whole_council_without_stopping_a_member(self):
        self.merged()
        self.assertEqual(self.next(), ["wait"])
        self.chat("alder", "post", "change it")
        alder = self.hold("alder")
        self.assertEqual(self.next(), ["wait"])
        self.chat("birch", "ready")
        self.assertIn("change it", self.chat("birch", "wait"))
        self.chat("birch", "ready")
        birch = self.hold("birch")
        self.assertEqual(self.next(), ["wait"])  # alder is not ready: it is nudged through its hold
        self.assertIn("run `", self.given(alder))
        self.chat("alder", "ready")
        alder = self.hold("alder")
        for step in ("revise", "finalize"):
            self.assertEqual(self.next(), ["step " + step])
            self.chat("secretary", "read")
            self.chat("secretary", "post", step)
            self.assertIn(step, self.given(alder))
            self.assertIn(step, self.given(birch))
            self.chat("alder", "ready")
            self.chat("birch", "ready")
            alder, birch = self.hold("alder"), self.hold("birch")
        self.assertEqual(self.next(), ["done"])
        self.assertIn("ended", self.given(alder))
        self.assertIn("ended", self.given(birch))

    def test_without_the_hook_a_member_that_stops_is_prompted(self):
        self.positions()
        for seat in ("alder", "birch"):
            self.assertIn(END, self.chat(seat, "wait"))
        self.assertEqual(self.next("alder"), ["wait"])
        self.assertEqual(self.next("birch"), ["step merge"])
        self.chat("secretary", "read")
        self.chat("secretary", "post", "draft 1")
        lines = self.next()
        self.assertEqual([line.split(":")[0] for line in lines], ["prompt alder", "prompt birch"])
        self.assertIn("draft 1", self.chat("alder", "read"))
        self.chat("alder", "post", "change it")
        self.assertEqual(self.next("alder"), ["wait"])  # ending its turn finishes its review
        self.chat("birch", "read")
        self.chat("birch", "ready")
        self.assertIn("change it", self.chat("birch", "wait"))

    def test_a_message_does_not_open_the_thread_until_the_review_is_finished(self):
        self.merged()
        self.chat("alder", "post", "I am trying the hook")
        self.chat("birch", "ready")
        self.assertIn(END, self.chat("birch", "wait"))
        self.assertIn("No new messages", self.chat("birch", "read"))
        self.chat("alder", "post", "it works")
        self.chat("alder", "wait")
        read = self.chat("birch", "read")
        self.assertIn("I am trying the hook", read)
        self.assertIn("it works", read)

    def test_wait_hands_over_the_draft_before_it_counts_as_a_review(self):
        self.positions()
        self.next("alder", "birch")
        self.chat("secretary", "read")
        self.chat("secretary", "post", "draft 1")
        self.assertIn("draft 1", self.chat("alder", "wait"))
        self.assertIsNone(self.state()["alder"]["responded_to"])

    def test_a_mark_holds_once_and_not_when_old(self):
        self.positions()
        printed = self.chat("alder", "wait")
        first = self.hook(printed)
        self.until(lambda: (self.state()["alder"].get("wait") or {}).get("pid"))
        self.assertIsNone(self.given(self.hook(printed)))
        self.assertIsNone(first.poll())
        printed = self.chat("birch", "wait")
        state = self.state()
        state["birch"]["wait"]["at"] -= 120
        with open(os.path.join(self.dir, "state.json"), "w") as f:
            json.dump(state, f)
        self.assertIsNone(self.given(self.hook(printed)))

    def test_the_hook_keeps_what_else_the_command_printed(self):
        self.positions()
        child = self.hook("before\n" + self.chat("alder", "wait") + "\nafter")
        self.next("birch")
        self.until(lambda: (self.state()["alder"].get("wait") or {}).get("pid"))
        self.next()
        self.chat("secretary", "read")
        self.chat("secretary", "post", "draft 1")
        given = self.given(child)
        self.assertTrue(given.startswith("before\n") and given.endswith("\nafter"))
        self.assertNotIn(END, given)

    def test_other_results_pass(self):
        for printed in ("hello", "[council-wait nonsense]", 'x [council-wait {"dir": "/nowhere"}]'):
            self.assertIsNone(self.given(self.hook(printed)))

    def test_the_council_ends_when_the_last_member_is_ready(self):
        self.positions()
        self.next("alder", "birch")
        for step in ("merge", "finalize"):
            self.chat("secretary", "read")
            self.chat("secretary", "post", step)
            self.next()
            for seat in ("alder", "birch"):
                self.chat(seat, "read")
                self.chat(seat, "ready")  # and it neither waits nor is reported as stopped
            self.assertEqual(self.next(), ["step finalize"] if step == "merge" else ["done"])

    def test_a_dead_hold_leaves_the_member_working_until_it_stops(self):
        self.positions()
        alder, _ = self.hold("alder"), self.hold("birch")
        os.kill(self.state()["alder"]["wait"]["pid"], 9)
        self.assertIsNone(self.given(alder))
        self.assertEqual(self.next(), ["wait"])
        self.assertEqual(self.next("alder"), ["step merge"])

    def test_the_secretary_is_woken_for_a_step_once(self):
        self.positions()
        watch = self.spawn("python3", COUNCIL, "wait", self.dir)
        self.until(lambda: self.state()["run"].get("watcher"))
        self.assertIn("already", self.run_council("wait", self.dir))
        self.assertNotIn("watch", self.run_council("next", self.dir))
        self.hold("alder")
        self.hold("birch")
        out, _ = watch.communicate(timeout=20)
        self.assertEqual(out.split("\n")[:2], ["step merge", "watch"])
        again = self.spawn("python3", COUNCIL, "wait", self.dir)
        time.sleep(12)
        self.assertIsNone(again.poll())  # the secretary is on that step

    def test_the_secretary_gets_a_report_when_nothing_calls_for_it(self):
        self.positions()
        self.hold("alder")
        out, _ = self.spawn("python3", COUNCIL, "wait", self.dir, "--minutes", "0.02").communicate(timeout=8)
        self.assertIn("alder waits; birch works", out)


if __name__ == "__main__":
    unittest.main()
