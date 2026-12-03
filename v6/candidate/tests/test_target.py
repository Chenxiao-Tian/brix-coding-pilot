"""Public behavioral examples; no implementation algorithm is prescribed."""
from collections import Counter
import tempfile
import unittest
from ivm import Engine

class PublicExamples(unittest.TestCase):
    def test_restart_keeps_original_retry_receipt(self):
        plan = {"sources": {"events": 1}, "nodes": [], "outputs": ["events"]}
        with tempfile.TemporaryDirectory() as folder:
            engine = Engine(plan, directory=folder)
            first = engine.commit("first", [("events", (1,), 2)])
            engine.commit("second", [("events", (1,), -1)])
            engine.compact()
            engine.close()
            engine = Engine(plan, directory=folder)
            try:
                self.assertEqual(engine.commit("first", [("events", [1], 1), ("events", (1,), 1)]), first)
                self.assertEqual(engine.version, 2)
                self.assertEqual(engine.snapshot("events"), Counter({(1,): 1}))
            finally:
                engine.close()


if __name__ == "__main__":
    unittest.main()
