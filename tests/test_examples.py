"""Run the course's Python examples without an API key: python -I tests/test_examples.py"""
import importlib.util, os, sys, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class AlwaysToolUse:
    """A model that never stops asking for tools."""
    calls = 0

    def __init__(self, **_):
        self.messages = self

    def create(self, **_):
        AlwaysToolUse.calls += 1
        block = types.SimpleNamespace(type="tool_use", name="nothing", input={}, id="t")
        return types.SimpleNamespace(stop_reason="tool_use", content=[block])


def load(path):
    sys.modules["anthropic"] = types.SimpleNamespace(
        Anthropic=AlwaysToolUse, RateLimitError=KeyError, APIStatusError=ValueError)
    spec = importlib.util.spec_from_file_location("example", os.path.join(ROOT, path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Examples(unittest.TestCase):
    def test_calculator_does_math(self):
        calc = load("examples/python-agent/simple-agent.py").calculate
        self.assertEqual(calc("2 ** 32"), "4294967296")
        self.assertEqual(calc("sum(1, 2, 3) + sqrt(16)"), "10.0")

    def test_calculator_cannot_run_code(self):
        calc = load("examples/python-agent/simple-agent.py").calculate
        for attack in ("().__class__.__base__.__subclasses__()", "__import__('os').system('id')",
                       "(1).real", "[c for c in ()]", "9 ** 9 ** 9", "factorial(10 ** 8)"):
            self.assertTrue(calc(attack).startswith("Error"), attack)

    def test_agent_loops_stop(self):
        os.environ["ANTHROPIC_API_KEY"] = "test"
        for path, run in (("examples/python-agent/simple-agent.py", "run_agent"),
                          ("templates/python-agent-template.py", "run_agent")):
            module = load(path)
            AlwaysToolUse.calls = 0
            self.assertIn("Stopped after", getattr(module, run)("x"))
            self.assertEqual(AlwaysToolUse.calls, module.MAX_TURNS, path)


if __name__ == "__main__":
    unittest.main()
