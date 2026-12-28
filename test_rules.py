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
        host.nondet.web = NS(get=lambda url: NS(body=b"POST,no,no,reference"))

    def read(self):
        return json.loads(self.c.inspect_record(self.key))

    def answer(self, fields):
        aliases = {'MATCH': 'EXACT', 'MISS': 'MISSING'}
        raw = {k: aliases.get(v, v) if isinstance(v, str) else v for k, v in fields.items()}
        host.nondet.exec_prompt = lambda prompt: json.dumps(raw)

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
            elif step["fn"] == "inspect_sample":
                self.answer(state["reviews"][-1]["fit"])
            getattr(self.c, step["fn"])(*step["args"])
            self.assertEqual(self.read(), state)

    def test_malformed_fails_closed(self):
        self.answer({"field": ["YES", "NO"]})
        with self.assertRaises(ValueError):
            scope["classify"]("rule", [], {"field": ["YES", "NO"]})

    def test_rank(self):
        self.assertEqual(scope["rank"]([dict(eligible=x, price=y) for x, y in
                                       [(False, 1), (True, 3), (True, 3), (True, 2)]]), [3, 1, 2])

    def test_examiner_cannot_bid(self):
        brief = "Lemon then rose then cedar without vanilla"
        self.c.request(1, brief, 500, third)
        for who in (owner, third):
            host.message.sender_address = who
            with self.assertRaises(ValueError):
                self.c.quote(self.key, 0, brief, 220)

    def test_veto_exhausts_book(self):
        brief = "Lemon then rose then cedar without vanilla"
        self.c.request(1, brief, 500, third)
        fit = dict(opening="EXACT", heart="ANALOGUE", base="EXACT", exclusion="CLEAR")
        self.answer(fit)
        host.message.sender_address = other
        self.c.quote(self.key, 0, brief, 220)
        host.message.sender_address = owner
        self.c.close(self.key, 1)
        with self.assertRaises(ValueError):
            self.c.inspect_sample(self.key, 2, brief)
        host.message.sender_address = third
        self.answer(dict(fit, exclusion="VETO"))
        self.c.inspect_sample(self.key, 2, brief)
        self.assertEqual(self.read()["status"], "UNFILLED")
        self.assertNotIn("winner", self.read())

    def test_equivalent_note(self):
        self.assertEqual(scope["canonical"]({"heart": "EXACT"}), scope["canonical"]({"heart": "ANALOGUE"}))


if __name__ == "__main__":
    unittest.main()
