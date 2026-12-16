# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/ratchet.py. The gate runs them in its lint step, before any metric is judged."""

from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import ratchet  # tools/ is on the path: the gate runs `python -m unittest discover -s tools -p "test_*.py"`

# verifytypes' exported symbol counts for a package it read: any total above 0.
SYMBOLS: dict[str, dict[str, int]] = {
	"exportedSymbolCounts": {"withKnownType": 3, "withAmbiguousType": 0, "withUnknownType": 1},
}


def run(output: str, status: int) -> ratchet.ToolRun:
	return ratchet.ToolRun(output, status)


def pyright_output(files: list[str], severity: str = "error") -> str:
	return json.dumps({"generalDiagnostics": [{"file": file, "severity": severity} for file in files]})


class Parsers(unittest.TestCase):
	def test_counted_accepts_agreeing_status_and_refuses_disagreeing(self) -> None:
		self.assertEqual(ratchet.counted("x", run("", 0), 0, ratchet.FOUND_ONE), 0)
		self.assertEqual(ratchet.counted("x", run("", 1), 2, ratchet.FOUND_ONE), 2)
		for status, count in ((1, 0), (0, 2), (2, 2)):
			with self.subTest(status=status, count=count), self.assertRaises(ratchet.ToolFailed):
				ratchet.counted("x", run("boom", status), count, ratchet.FOUND_ONE)

	def test_pyright_splits_app_from_tests_and_ignores_warnings(self) -> None:
		output = pyright_output(
			["/r/app/claim.py", "/r/app/tests/test_claim.py", "/r/app/doctype/x/test_x.py"]
		)
		mixed = json.loads(output)
		mixed["generalDiagnostics"].append({"file": "/r/app/claim.py", "severity": "warning"})
		tool = run(json.dumps(mixed), 1)
		self.assertEqual(ratchet.pyright_errors(tool, tests=False), 1)
		self.assertEqual(ratchet.pyright_errors(tool, tests=True), 2)

	def test_pyright_refuses_a_crash_and_non_json(self) -> None:
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.pyright_errors(run(pyright_output([]), 2), tests=False)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.pyright_errors(run("Traceback", 1), tests=False)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.pyright_errors(run("{}", 0), tests=False)

	def test_type_completeness_is_a_percentage_that_agrees_with_the_status(self) -> None:
		def score(value: float) -> str:
			return json.dumps({"typeCompleteness": {"completenessScore": value, **SYMBOLS}})

		self.assertEqual(ratchet.type_completeness(run(score(1.0), 0)), 100.0)
		self.assertEqual(ratchet.type_completeness(run(score(0.123456), 1)), 12.3456)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(score(0.5), 0))
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(score(1.0), 1))

	def test_type_completeness_with_no_public_symbols_is_a_failed_tool(self) -> None:
		# zephyrex_core run 883, bookings run 1006: verifytypes never read the package and scored 0.0.
		unread = {
			"typeCompleteness": {
				"completenessScore": 0.0,
				"exportedSymbolCounts": {"withKnownType": 0, "withAmbiguousType": 0, "withUnknownType": 0},
			},
			"generalDiagnostics": [
				{"severity": "error", "message": 'Package "app" not found\nmore'},
				{"x": 1},
			],
		}
		reason = 'no public symbols in the package: Package "app" not found$'
		with self.assertRaisesRegex(ratchet.ToolFailed, reason):
			ratchet.type_completeness(run(json.dumps(unread), 1))
		with self.assertRaisesRegex(ratchet.ToolFailed, "no diagnostics"):
			ratchet.type_completeness(run(json.dumps({**unread, "generalDiagnostics": "?"}), 1))
		with self.assertRaisesRegex(ratchet.ToolFailed, "no diagnostics"):
			ratchet.type_completeness(run(json.dumps({**unread, "generalDiagnostics": [{"message": ""}]}), 1))
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(json.dumps(unread), 1), fork())
		bad_counts: list[object] = [
			"?",
			{"withKnownType": 1, "withAmbiguousType": 0},
			{**SYMBOLS["exportedSymbolCounts"], "withUnknownType": 0.5},
		]
		for counts in bad_counts:
			broken = {"typeCompleteness": {"completenessScore": 1.0, "exportedSymbolCounts": counts}}
			with self.assertRaises(ratchet.ToolFailed):
				ratchet.type_completeness(run(json.dumps(broken), 0))
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(json.dumps({"typeCompleteness": {"completenessScore": 1.0}}), 0))

	def test_vulture_counts_lines_with_its_status_3(self) -> None:
		self.assertEqual(
			ratchet.vulture_findings(run("a.py:1: unused import 'x' (90% confidence)\n\n", 3)), 1
		)
		self.assertEqual(ratchet.vulture_findings(run("", 0)), 0)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.vulture_findings(run("a.py:1: unused", 1))

	def test_tsc_counts_error_codes(self) -> None:
		output = "a.js(1,2): error TS7006: Parameter 'x' implicitly has an 'any' type.\nb.js(3,4): error TS2339: no\n"
		self.assertEqual(ratchet.tsc_errors(run(output, 2)), 2)
		self.assertEqual(ratchet.tsc_errors(run(output, 1)), 2)
		self.assertEqual(ratchet.tsc_errors(run("", 0)), 0)

	def test_type_coverage_percentage_and_empty_project(self) -> None:
		self.assertEqual(ratchet.js_type_coverage(run('{"correctCount": 199, "totalCount": 200}', 0)), 99.5)
		self.assertEqual(ratchet.js_type_coverage(run('{"correctCount": 0, "totalCount": 0}', 0)), 100.0)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.js_type_coverage(run('{"percent": 99}', 0))

	def test_biome_counts_error_and_warning_annotations(self) -> None:
		output = "::error file=a.js::x\n::warning file=a.js::y\n::notice file=a.js::z\nsummary\n"
		self.assertEqual(ratchet.biome_findings(run(output, 1)), 2)
		self.assertEqual(ratchet.biome_findings(run("Checked 2 files", 0)), 0)

	def test_junit_counts_every_report(self) -> None:
		with tempfile.TemporaryDirectory() as folder:
			directory = Path(folder)
			(directory / "junit-site.xml").write_text(
				"<testsuites><testsuite><testcase/><testcase/></testsuite></testsuites>"
			)
			(directory / "junit-pure.xml").write_text("<testsuite><testcase/></testsuite>")
			self.assertEqual(ratchet.junit_tests(directory), 3)
		with tempfile.TemporaryDirectory() as folder, self.assertRaises(ratchet.ToolFailed):
			ratchet.junit_tests(Path(folder))

	def test_junit_counts_every_document_in_one_report(self) -> None:
		# bench run-tests writes one document per test category into the one file (Helcim run 193).
		document = (
			'<?xml version="1.0" encoding="UTF-8"?>\n<testsuites><testsuite>{}</testsuite></testsuites>\n'
		)
		with tempfile.TemporaryDirectory() as folder:
			directory = Path(folder)
			(directory / "junit-site.xml").write_text(
				document.format("<testcase/>" * 2)
				+ document.format("<testcase/>")
				+ document.format("<testcase/>" * 3)
			)
			self.assertEqual(ratchet.junit_tests(directory), 6)

	def test_junit_refuses_a_report_that_is_not_xml(self) -> None:
		with tempfile.TemporaryDirectory() as folder, self.assertRaises(ratchet.ToolFailed):
			directory = Path(folder)
			(directory / "junit-site.xml").write_text("<testsuite><testcase/>")
			ratchet.junit_tests(directory)


class Scans(unittest.TestCase):
	def test_suppressions_todos_and_dry_todos(self) -> None:
		text = (
			"x = 1  # type: ignore\ny()  # noqa: E501\n# TODO tidy\n# TODO(#12) linked\n# TODO(dry) shared\n"
		)
		counts = ratchet.scan_text("app/claim.py", text)
		self.assertEqual(counts["suppressions"], 2)
		self.assertEqual(counts["todo_unlinked"], 1)
		self.assertEqual(counts["dry_todo"], 1)

	def test_js_suppressions(self) -> None:
		text = "// @ts-ignore\n// @ts-nocheck\n// biome-ignore lint: x\n/* eslint-disable */\n"
		self.assertEqual(ratchet.scan_text("app/public/js/a.js", text)["suppressions"], 4)

	def test_stylesheets_count_important_and_raw_colours_outside_custom_properties(self) -> None:
		text = ":root {\n  --nhw-accent: #123456;\n}\n.a { color: #fff !important; background: rgba(0,0,0,.1); }\n"
		counts = ratchet.scan_text("app/public/css/a.css", text)
		self.assertEqual(counts["css_important"], 1)
		self.assertEqual(counts["css_raw_colours"], 2)
		self.assertEqual(ratchet.scan_text("app/claim.py", "x = '#fff !important'")["css_raw_colours"], 0)

	def test_the_ratchets_own_files_and_other_files_do_not_count(self) -> None:
		for path in (ratchet.SELF, ratchet.SELF_TESTS, "README.md", "app/fixtures/x.json"):
			self.assertEqual(sum(ratchet.scan_text(path, "# type: ignore TODO !important #fff").values()), 0)

	def test_doctype_test_gaps(self) -> None:
		paths = [
			"app/app/doctype/home/home.py",
			"app/app/doctype/home/test_home.py",
			"app/app/doctype/window/window.py",
			"app/app/doctype/window/window.json",
			"app/app/claim.py",
		]
		self.assertEqual(ratchet.doctype_test_gaps(paths), 1)


DIFF = """diff --git a/app/new.py b/app/new.py
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/app/new.py
@@ -0,0 +1,3 @@
+a = 1
+b = 2
+c = 3
diff --git a/app/old.py b/app/old.py
index 2222222..3333333 100644
--- a/app/old.py
+++ b/app/old.py
@@ -4,0 +5,2 @@ def f():
+    g()
+    h()
@@ -9 +11 @@ def k():
-    x
+    y
@@ -20,2 +21,0 @@ def m():
-    p
-    q
"""


def fork() -> ratchet.Fork:
	return ratchet.Fork(
		"/r",
		{
			"app/new.py": None,
			"app/old.py": frozenset({5, 6, 11}),
			"app/public/js/a.js": frozenset({3}),
			"app/app/doctype/store/store.py": None,
		},
	)


class ForkMode(unittest.TestCase):
	def test_parse_diff_keeps_new_files_whole_and_added_lines_of_changed_ones(self) -> None:
		self.assertEqual(ratchet.parse_diff(DIFF), {"app/new.py": None, "app/old.py": [5, 6, 11]})

	def test_owns_reads_absolute_and_relative_paths(self) -> None:
		lines = fork()
		self.assertTrue(lines.owns("/r/app/new.py", 400))
		self.assertTrue(lines.owns("app/old.py", 11))
		self.assertTrue(lines.owns("./app/old.py", 5))
		self.assertFalse(lines.owns("/r/app/old.py", 7))
		self.assertFalse(lines.owns("/r/app/old.py", None))
		self.assertFalse(lines.owns("/r/app/upstream.py", 1))
		self.assertEqual(lines.added(), ["app/app/doctype/store/store.py", "app/new.py"])
		self.assertEqual(
			ratchet.fork_files(lines, ".py", "all"),
			["app/app/doctype/store/store.py", "app/new.py", "app/old.py"],
		)
		self.assertEqual(ratchet.module_name("app/app/__init__.py"), "app.app")
		vendored = ratchet.Fork("/r", {"app/public/js/vendor/x.js": None, "app/public/js/a.js": None})
		self.assertEqual(ratchet.fork_files(vendored, ".js", "added"), ["app/public/js/a.js"])

	def test_pyright_counts_only_fork_lines(self) -> None:
		def error(file: str, line: int) -> dict[str, object]:
			return {"file": file, "severity": "error", "range": {"start": {"line": line - 1}}}

		diagnostics = [
			error("/r/app/new.py", 2),
			error("/r/app/old.py", 6),
			error("/r/app/old.py", 7),
			error("/r/app/upstream.py", 1),
			{"file": "/r/app/old.py", "severity": "error"},
		]
		output = json.dumps({"generalDiagnostics": diagnostics})
		self.assertEqual(ratchet.pyright_errors(run(output, 1), tests=False, fork=fork()), 2)
		self.assertEqual(ratchet.pyright_errors(run(output, 1), tests=False), 5)

	def test_line_findings_count_only_fork_lines(self) -> None:
		vulture = "app/new.py:1: unused variable 'a' (60% confidence)\napp/old.py:7: unused function 'k'\n"
		self.assertEqual(ratchet.vulture_findings(run(vulture, 3), fork()), 1)
		tsc = "app/public/js/a.js(3,1): error TS2304: x\napp/public/js/a.js(4,1): error TS2304: y\n"
		self.assertEqual(ratchet.tsc_errors(run(tsc, 2), fork()), 1)
		biome = "::error title=x,file=app/public/js/a.js,line=3,col=1::x\n::warning file=b.js,line=3::y\n"
		self.assertEqual(ratchet.biome_findings(run(biome, 1), fork()), 1)

	def test_completeness_counts_only_the_fork_modules_exported_symbols(self) -> None:
		def symbol(name: str, known: bool, exported: bool = True) -> dict[str, object]:
			return {"name": name, "isTypeKnown": known, "isExported": exported}

		symbols = [
			symbol("app.new.a", True),
			symbol("app.new.b", False),
			symbol("app.new._c", False, exported=False),
			symbol("app.old.f", False),
			symbol("app.app.doctype.store.store.Store", True),
			symbol("app.newer.x", False),
		]
		output = json.dumps({"typeCompleteness": {"completenessScore": 0.1, "symbols": symbols, **SYMBOLS}})
		self.assertEqual(ratchet.type_completeness(run(output, 1), fork()), 66.6667)
		empty = json.dumps({"typeCompleteness": {"symbols": [symbol("app.old.f", False)], **SYMBOLS}})
		self.assertEqual(ratchet.type_completeness(run(empty, 1), fork()), 100.0)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(output, 2), fork())

	def test_scans_read_only_fork_lines_and_fork_doctypes(self) -> None:
		lines = fork()
		text = "\n".join(f"x{number}  # noqa" for number in range(1, 13))
		self.assertEqual(ratchet.owned_text("app/old.py", text, lines).count("noqa"), 3)
		self.assertEqual(ratchet.owned_text("app/new.py", text, lines), text)
		self.assertEqual(ratchet.owned_text("app/upstream.py", text, lines), "")
		paths = ["app/app/doctype/store/store.py", "app/app/doctype/upstream/upstream.py"]
		self.assertEqual(ratchet.doctype_test_gaps(paths), 2)
		self.assertEqual(ratchet.doctype_test_gaps(paths, lines.added()), 1)

	def test_forklines_files_and_a_fork_scan_through_main(self) -> None:
		with tempfile.TemporaryDirectory() as folder:
			root = Path(folder)

			def git(*args: str) -> str:
				return subprocess.run(
					["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", folder, *args],
					capture_output=True,
					check=True,
					text=True,
				).stdout.strip()

			git("init", "-q")
			(root / "up.py").write_text("a = 1  # noqa\nb = 2\n")
			git("add", "up.py")
			git("commit", "-q", "-m", "upstream")
			base = git("rev-parse", "HEAD")
			(root / "up.py").write_text("a = 1  # noqa\nb = 3  # noqa\n")
			(root / "ours.py").write_text("c = 1  # TODO later\n")
			git("add", "up.py", "ours.py")
			git("commit", "-q", "-m", "fork")
			lines, scanned = root / "lines.json", root / "scan.json"
			with redirect_stdout(io.StringIO()) as output:
				self.assertEqual(ratchet.main(["forklines", folder, base, str(lines)]), 0)
				self.assertEqual(ratchet.main(["files", str(lines), ".py", "added"]), 0)
				self.assertEqual(ratchet.main(["scan", folder, str(scanned), str(lines)]), 0)
			self.assertEqual(output.getvalue(), "ours.py\n")
			self.assertEqual(ratchet.read_fork(lines).lines, {"ours.py": None, "up.py": frozenset({2})})
			counts = json.loads(scanned.read_text())
			self.assertEqual((counts["suppressions"], counts["todo_unlinked"]), (1, 1))
			# Measured whole, vendored third-party code is still skipped.
			(root / "app/public/js/vendor").mkdir(parents=True)
			(root / "app/public/js/vendor/lib.js").write_text("/* eslint-disable */ // TODO upstream\n")
			git("add", "app/public/js/vendor/lib.js")
			git("commit", "-q", "-m", "vendor")
			self.assertEqual(ratchet.main(["scan", folder, str(scanned)]), 0)
			counts = json.loads(scanned.read_text())
			self.assertEqual((counts["suppressions"], counts["todo_unlinked"]), (2, 1))

	def test_coverage_misses_count_only_on_fork_lines(self) -> None:
		report: dict[str, object] = {
			"files": {
				"../apps/app/app/new.py": {"missing_lines": [7], "missing_branches": []},
				"/b/apps/app/app/old.py": {
					"missing_lines": [5, 7],
					"missing_branches": [[11, 14], [3, 4], [-1]],
				},
				"../apps/app/app/upstream.py": {"missing_lines": [1], "missing_branches": [[1, 2]]},
				"../apps/other/app/new.py": {"missing_lines": [1]},
			}
		}
		missed = ratchet.missed_fork_lines(report, Path("/b/sites"), Path("/b/apps/app"), fork())
		self.assertEqual(missed, ["app/new.py:7", "app/old.py:5", "app/old.py:11"])
		with tempfile.TemporaryDirectory() as folder:
			path, lines = Path(folder) / "coverage.json", Path(folder) / "lines.json"
			path.write_text(json.dumps(report))
			lines.write_text(json.dumps({"root": "/r", "lines": {"app/new.py": None}}))
			with redirect_stdout(io.StringIO()) as output:
				self.assertEqual(
					ratchet.main(["forkcoverage", str(path), "/b/sites", "/b/apps/app", str(lines)]), 1
				)
			self.assertIn("UNCOVERED app/new.py:7", output.getvalue())
			path.write_text(json.dumps({"files": {}}))
			with redirect_stdout(io.StringIO()):
				self.assertEqual(
					ratchet.main(["forkcoverage", str(path), "/b/sites", "/b/apps/app", str(lines)]), 0
				)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.missed_fork_lines({"files": []}, Path("/b/sites"), Path("/b/apps/app"), fork())

	def test_failures_lists_failed_and_errored_cases_across_documents(self) -> None:
		document = '<?xml version="1.0"?>\n<testsuites><testsuite>{}</testsuite></testsuites>\n'
		passed = '<testcase classname="m.A" name="test_ok"/>'
		failed = '<testcase classname="m.A" name="test_bad"><failure/></testcase>'
		errored = '<testcase classname="n.B" name="test_err"><error/></testcase>'
		text = document.format(passed + failed) + document.format(errored)
		self.assertEqual(ratchet.junit_failures(text), ["m.A.test_bad", "n.B.test_err"])
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.junit_failures("<testsuite>")
		with tempfile.TemporaryDirectory() as folder:
			path = Path(folder) / "junit.xml"
			path.write_text(text)
			with redirect_stdout(io.StringIO()) as output:
				self.assertEqual(ratchet.main(["failures", str(path)]), 0)
			self.assertEqual(output.getvalue(), "m.A.test_bad\nn.B.test_err\n")

	def test_measure_dir_without_fork_lines_is_measured_whole(self) -> None:
		with tempfile.TemporaryDirectory() as folder:
			self.assertIsNone(ratchet.load_fork(Path(folder)))
			(Path(folder) / ratchet.FORK_LINES).write_text('{"root": "/r", "lines": {"a.py": "x"}}')
			with self.assertRaises(ratchet.ToolFailed):
				ratchet.load_fork(Path(folder))


class Judging(unittest.TestCase):
	def metric(self, direction: ratchet.Direction) -> ratchet.Metric:
		return ratchet.Metric("m", direction, "fast", lambda _directory: 0, "")

	def test_judge_both_directions(self) -> None:
		down, up = self.metric("decrease"), self.metric("increase")
		self.assertEqual(ratchet.judge(down, None, 5).kind, "seed")
		self.assertEqual(ratchet.judge(down, 5, 5).kind, "unchanged")
		self.assertEqual(ratchet.judge(down, 5, 4).kind, "improved")
		self.assertEqual(ratchet.judge(down, 5, 6).kind, "regression")
		self.assertEqual(ratchet.judge(up, 99.5, 99.6).kind, "improved")
		self.assertEqual(ratchet.judge(up, 99.5, 99.4).kind, "regression")

	def test_baseline_refuses_unknown_metrics_and_non_numbers(self) -> None:
		with tempfile.TemporaryDirectory() as folder:
			path = Path(folder) / "b.json"
			self.assertEqual(ratchet.load_baseline(path), {})
			path.write_text('{"retired_metric": 1}')
			with self.assertRaises(ratchet.ToolFailed):
				ratchet.load_baseline(path)
			path.write_text('{"test_count": true}')
			with self.assertRaises(ratchet.ToolFailed):
				ratchet.load_baseline(path)


def measures(directory: Path, *, python_errors: int, tests: int) -> None:
	"""Saved tool output for every metric, as ci.sh writes it."""

	def save(name: str, output: str, status: int) -> None:
		(directory / f"{name}.out").write_text(output)
		(directory / f"{name}.rc").write_text(f"{status}\n")

	save("basedpyright", pyright_output(["/r/app/a.py"] * python_errors), 1 if python_errors else 0)
	save("verifytypes", json.dumps({"typeCompleteness": {"completenessScore": 1.0, **SYMBOLS}}), 0)
	save("vulture", "", 0)
	save("tsc", "", 0)
	save("type-coverage", '{"correctCount": 10, "totalCount": 10}', 0)
	save("biome", "", 0)
	(directory / "scan.json").write_text(
		json.dumps(
			dict.fromkeys(
				(
					"suppressions",
					"todo_unlinked",
					"dry_todo",
					"doctype_test_gaps",
					"css_important",
					"css_raw_colours",
				),
				0,
			)
		)
	)
	(directory / "junit-site.xml").write_text("<testsuite>" + "<testcase/>" * tests + "</testsuite>")


class Flow(unittest.TestCase):
	def phases(
		self, baseline: dict[str, float], *, python_errors: int, tests: int
	) -> tuple[int, int, int, str]:
		with tempfile.TemporaryDirectory() as folder:
			directory = Path(folder)
			measures(directory, python_errors=python_errors, tests=tests)
			baseline_path, verdicts = directory / "baseline.json", directory / "verdicts"
			baseline_path.write_text(json.dumps(baseline))
			output = io.StringIO()
			with redirect_stdout(output):
				fast = ratchet.check("fast", directory, baseline_path, verdicts)
				slow = ratchet.check("slow", directory, baseline_path, verdicts)
				end = ratchet.final(verdicts, baseline_path)
			return fast, slow, end, output.getvalue()

	def current(self, python_errors: int, tests: int) -> dict[str, float]:
		return {
			metric.name: {"python_type_errors": python_errors, "test_count": tests}.get(
				metric.name, 100.0 if metric.direction == "increase" else 0
			)
			for metric in ratchet.METRICS
		}

	def test_a_current_baseline_passes(self) -> None:
		fast, slow, end, output = self.phases(self.current(3, 7), python_errors=3, tests=7)
		self.assertEqual((fast, slow, end), (0, 0, 0), output)

	def test_a_regression_fails_its_phase(self) -> None:
		fast, slow, _end, output = self.phases(self.current(3, 7), python_errors=4, tests=6)
		self.assertEqual((fast, slow), (ratchet.EXIT_REGRESSION, ratchet.EXIT_REGRESSION))
		self.assertIn("RATCHET_REGRESSION python_type_errors 3 -> 4", output)
		self.assertIn("RATCHET_REGRESSION test_count 7 -> 6", output)

	def test_an_improvement_or_a_seed_fails_at_the_end_with_the_baseline_to_commit(self) -> None:
		_fast, _slow, end, output = self.phases(self.current(3, 7), python_errors=2, tests=7)
		self.assertEqual(end, ratchet.EXIT_STALE)
		printed = output.split("RATCHET_BASELINE_BEGIN\n")[1].split("RATCHET_BASELINE_END")[0]
		self.assertEqual(json.loads(printed)["python_type_errors"], 2)
		_fast, _slow, end, output = self.phases({}, python_errors=0, tests=7)
		self.assertEqual(end, ratchet.EXIT_STALE)
		self.assertEqual(
			set(json.loads(output.split("RATCHET_BASELINE_BEGIN\n")[1].split("RATCHET_BASELINE_END")[0])),
			{metric.name for metric in ratchet.METRICS},
		)

	def test_an_unmeasured_phase_fails_the_end(self) -> None:
		with tempfile.TemporaryDirectory() as folder:
			directory = Path(folder)
			measures(directory, python_errors=0, tests=1)
			verdicts = directory / "verdicts"
			with redirect_stdout(io.StringIO()) as output:
				ratchet.check("fast", directory, directory / "none.json", verdicts)
				self.assertEqual(ratchet.final(verdicts, directory / "none.json"), ratchet.EXIT_TOOL)
			self.assertIn("RATCHET_UNMEASURED test_count", output.getvalue())

	def test_a_failed_run_prints_no_baseline(self) -> None:
		# lending f50af18 run 947: tests errored (rc 1) and the end still printed RATCHET_STALE test_count.
		with tempfile.TemporaryDirectory() as folder:
			directory = Path(folder)
			measures(directory, python_errors=0, tests=3)
			baseline_path, verdicts = directory / "baseline.json", directory / "verdicts"
			baseline_path.write_text(json.dumps(self.current(0, 7)))
			with redirect_stdout(io.StringIO()) as output:
				ratchet.check("fast", directory, baseline_path, verdicts)
				ratchet.check("slow", directory, baseline_path, verdicts)
				self.assertEqual(ratchet.final(verdicts, baseline_path, run_failed=True), 0)
				self.assertEqual(ratchet.main(["final", str(verdicts), str(baseline_path), "failed"]), 0)
			self.assertNotIn("RATCHET_STALE", output.getvalue())
			self.assertNotIn("RATCHET_BASELINE_BEGIN", output.getvalue())
			self.assertIn("no baseline is judged or printed", output.getvalue())

	def test_a_baseline_block_holds_every_metric_or_is_refused(self) -> None:
		every = self.current(2, 5)
		self.assertEqual(list(json.loads(ratchet.baseline_block(every))), [m.name for m in ratchet.METRICS])
		broken_cases: list[dict[str, object]] = [
			{name: value for name, value in every.items() if name != "test_count"},
			{},
			{**every, "test_count": "5"},
			{**every, "not_a_metric": 1},
		]
		for broken in broken_cases:
			with self.assertRaises(ratchet.ToolFailed):
				ratchet.baseline_block(broken)

	def test_main_reports_a_failed_tool_and_usage(self) -> None:
		with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()) as output:
			self.assertEqual(
				ratchet.main(["check", "fast", folder, f"{folder}/b", f"{folder}/v"]), ratchet.EXIT_TOOL
			)
			self.assertEqual(ratchet.main(["nonsense"]), ratchet.EXIT_USAGE)
		self.assertIn("RATCHET_TOOL_FAILED", output.getvalue())


if __name__ == "__main__":
	unittest.main()
