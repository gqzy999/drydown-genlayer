"""Run the actual transition functions with a small, deterministic host double."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch


def public(fn):
    return fn


owner, other, third = ["0x" + x * 40 for x in "abc"]
host = NS(Contract=object, message=NS(sender_address=owner),
          public=NS(write=public, view=public), vm=NS(UserError=ValueError),
          eq_principle=NS(strict_eq=lambda f: f()), nondet=NS())
source = Path(__file__).parent / "contracts/main.py"
scope = {}
with patch.dict(sys.modules, {"genlayer": NS(gl=host, TreeMap=dict)}):
    exec(compile(source.read_text(), str(source), "exec"), scope)


class Rules(unittest.TestCase):
    def setUp(self):
        self.c = scope["Drydown"]()
        self.c.records = {}
        self.key = owner + "/1"
        host.message.sender_address = owner

    def read(self):
        return json.loads(self.c.inspect_record(self.key))

    def answer(self, fields):
        host.nondet.exec_prompt = lambda prompt: json.dumps(fields)

    def test_replay_recorded_transitions(self):
        """Reuse recorded findings, rerun each signed transition and compare all state."""
        import hashlib
        evidence = json.loads((source.parent.parent / "evidence.json").read_text())
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), evidence["source_sha256"])
        self.key = evidence["key"]
        for step in evidence["steps"]:
            host.message.sender_address = step["sender"].lower()
            state = step["state"]
            if step["fn"] == "quote":
                self.answer(state["offers"][-1]["fit"])
            getattr(self.c, step["fn"])(*step["args"])
            self.assertEqual(self.read(), state)

    def test_malformed_fails_closed(self):
        self.answer({"field": ["YES", "NO"]})
        with self.assertRaises(ValueError):
            scope["classify"]("rule", [], {"field": ["YES", "NO"]})

    def test_normalization(self):
        self.answer({"field": " yes "})
        self.assertEqual(scope["classify"]("rule", [], {"field": ["YES"]}), {"field": "YES"})

    def test_tie_and_veto(self):
        self.assertEqual(scope["rank"]([dict(eligible=x, price=y) for x, y in
                                       [(False, 1), (True, 3), (True, 3), (True, 2)]]), [3, 1, 2])

    def test_buyer_cannot_override(self):
        brief = "Lemon then rose then cedar without vanilla"
        self.c.request(1, brief, 500)
        for i, seller in enumerate([other, third]):
            host.message.sender_address = seller
            self.answer(dict(opening="MATCH", heart="MATCH", base="MATCH",
                             exclusion=["VETO", "CLEAR"][i]))
            self.c.quote(self.key, i, brief, 200+i)
            with self.assertRaises(ValueError):
                self.c.quote(self.key, i+1, brief, 200)
        host.message.sender_address = owner
        with self.assertRaises(ValueError):
            self.c.close(self.key, 1)
        self.c.close(self.key, 2)
        self.assertEqual(self.read()["winner"], 1)
        with self.assertRaises(ValueError):
            self.c.confirm(self.key, 3)
        host.message.sender_address = third
        self.c.confirm(self.key, 3)
        self.assertEqual(self.read()["status"], "CONFIRMED")


if __name__ == "__main__":
    unittest.main()
