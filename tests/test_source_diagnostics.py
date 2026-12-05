import unittest

from source_diagnostics import inspect_source


class SourceDiagnosticsTests(unittest.TestCase):
    def test_syntax_error(self):
        self.assertEqual(inspect_source("def solve(")["status"], "syntax_error")

    def test_missing_and_duplicate(self):
        self.assertEqual(inspect_source("x=2")["status"], "missing_solve")
        self.assertEqual(inspect_source("def solve(): pass\ndef solve(): pass")["status"], "duplicate_solve")

    def test_async(self):
        self.assertEqual(inspect_source("async def solve(): pass")["status"], "async_solve_unsupported")

    def test_flags_and_imports(self):
        result = inspect_source("import os\nfrom math import sqrt\ndef solve(x):\n    return eval(x)")
        self.assertEqual(result["imports"], ["math", "os"])
        self.assertEqual(result["direct_calls_for_review"], [{"line":4,"name":"eval"}])
        self.assertEqual(result["positional_parameters"], 1)

    def test_never_executes(self):
        result = inspect_source("raise RuntimeError('not executed')\ndef solve(x): return x")
        self.assertEqual(result["status"], "ok")

    def test_size_bound(self):
        self.assertEqual(inspect_source(" " * 50001)["status"], "source_too_large")
