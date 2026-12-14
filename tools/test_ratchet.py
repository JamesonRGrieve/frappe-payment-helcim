# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/ratchet.py. The gate runs them in its lint step, before any metric is judged."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import ratchet  # tools/ is on the path: the gate runs `python -m unittest discover -s tools -p "test_*.py"`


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
			return json.dumps({"typeCompleteness": {"completenessScore": value}})

		self.assertEqual(ratchet.type_completeness(run(score(1.0), 0)), 100.0)
		self.assertEqual(ratchet.type_completeness(run(score(0.123456), 1)), 12.3456)
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(score(0.5), 0))
		with self.assertRaises(ratchet.ToolFailed):
			ratchet.type_completeness(run(score(1.0), 1))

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
	save("verifytypes", json.dumps({"typeCompleteness": {"completenessScore": 1.0}}), 0)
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

	def test_main_reports_a_failed_tool_and_usage(self) -> None:
		with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()) as output:
			self.assertEqual(
				ratchet.main(["check", "fast", folder, f"{folder}/b", f"{folder}/v"]), ratchet.EXIT_TOOL
			)
			self.assertEqual(ratchet.main(["nonsense"]), ratchet.EXIT_USAGE)
		self.assertIn("RATCHET_TOOL_FAILED", output.getvalue())


if __name__ == "__main__":
	unittest.main()
