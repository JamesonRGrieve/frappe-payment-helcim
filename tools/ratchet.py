#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""One-way quality ratchets for a Frappe app (Frappe App Testing Standard → Ratchets).

Each metric is measured on every gate run and compared with the app's tracked `.ratchet-baseline.json`. A metric may
improve and may never regress (Code Quality and Testing → Gates and ratchets). The checkout is read-only in the gate,
so the gate never writes the baseline: an improvement, or a metric with no baseline yet, fails the run at its end with
the whole baseline to commit, printed between RATCHET_BASELINE_BEGIN and RATCHET_BASELINE_END. A regression fails at
once, in the tier that measured it. A metric at its best value (0, or 100%) is locked there.

    ratchet.py check <phase> <measure dir> <baseline> <verdict file>   judge one phase's metrics, append the verdicts
    ratchet.py final <verdict file> <baseline>                          after the last phase: fail on stale baselines
    ratchet.py scan <root> <out file>                                   the source-scan metrics, from tracked files

The measure dir holds each tool's raw output, under the names in METRICS; this script parses it, so the parsing is
unit-tested (tools/test_ratchet.py) and every tool's own exit status is checked against what it reported.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypeIs

Direction = Literal["decrease", "increase"]
Phase = Literal["fast", "slow"]
Number = int | float

# Exit status a tool gives when it ran to completion: the statuses it gives with nothing found, and with findings.
# Anything else, or a status that disagrees with the count, is the tool failing, so its count measures nothing.
CLEAN = frozenset({0})
FOUND_ONE = frozenset({1})
FOUND_TSC = frozenset({1, 2})  # tsc: 1 diagnostics with output skipped, 2 diagnostics with output emitted
FOUND_VULTURE = frozenset({3})
FAILURE_OUTPUT_CHARS = 500
PERCENT_PLACES = 2
COMPLETENESS_PLACES = 4
PERFECT_PERCENT = 100.0

EXIT_REGRESSION = 3
EXIT_STALE = 4
EXIT_TOOL = 5
EXIT_USAGE = 2


class ToolFailed(RuntimeError):
	"""A checker did not run to completion, so its count measures nothing."""


@dataclass(frozen=True)
class ToolRun:
	"""A tool's raw output and exit status, as ci.sh saved them: <name>.out and <name>.rc."""

	output: str
	status: int


def read_run(directory: Path, name: str) -> ToolRun:
	output_file = directory / f"{name}.out"
	status_file = directory / f"{name}.rc"
	if not output_file.is_file() or not status_file.is_file():
		raise ToolFailed(f"{name}: no saved output in {directory}")
	return ToolRun(
		output_file.read_text(encoding="utf-8", errors="replace"), int(status_file.read_text().strip())
	)


def counted(tool: str, run: ToolRun, count: int, found: frozenset[int]) -> int:
	"""`count` findings, if the exit status agrees: a clean status with none, or a found status with some."""
	if (run.status in CLEAN and count == 0) or (run.status in found and count > 0):
		return count
	raise ToolFailed(
		f"{tool} exited {run.status} with {count} findings: {run.output.strip()[-FAILURE_OUTPUT_CHARS:]}"
	)


def is_object(value: object) -> TypeIs[dict[str, object]]:
	"""A JSON object: json.loads gives str keys and JSON values, so a dict from it is a dict[str, object]."""
	return isinstance(value, dict)


def is_array(value: object) -> TypeIs[list[object]]:
	return isinstance(value, list)


def _json(tool: str, text: str) -> dict[str, object]:
	try:
		data: object = json.loads(text)
	except json.JSONDecodeError as error:
		raise ToolFailed(
			f"{tool}: output is not JSON ({error}): {text.strip()[:FAILURE_OUTPUT_CHARS]}"
		) from error
	if not is_object(data):
		raise ToolFailed(f"{tool}: output is not a JSON object")
	return data


def _field(tool: str, data: dict[str, object], *path: str) -> object:
	node: object = data
	for key in path:
		if not is_object(node) or key not in node:
			raise ToolFailed(f"{tool}: output has no {'.'.join(path)}")
		node = node[key]
	return node


def is_test_path(path: str) -> bool:
	"""A test module: under a tests/ folder, or named test_*.py."""
	parts = Path(path).parts
	return "tests" in parts or Path(path).name.startswith("test_")


def pyright_errors(run: ToolRun, tests: bool) -> int:
	"""basedpyright --outputjson: the error diagnostics in app modules (tests=False) or in test modules."""
	data = _json("basedpyright", run.output)
	diagnostics = _field("basedpyright", data, "generalDiagnostics")
	if not is_array(diagnostics):
		raise ToolFailed("basedpyright: generalDiagnostics is not a list")
	errors = [
		str(item.get("file", ""))
		for item in diagnostics
		if is_object(item) and item.get("severity") == "error"
	]
	counted("basedpyright", run, len(errors), FOUND_ONE)
	return sum(1 for path in errors if is_test_path(path) == tests)


def type_completeness(run: ToolRun) -> float:
	"""basedpyright --verifytypes --outputjson: the share of the package's public symbols with a known type, in %."""
	data = _json("verifytypes", run.output)
	score = _field("verifytypes", data, "typeCompleteness", "completenessScore")
	if not isinstance(score, int | float):
		raise ToolFailed("verifytypes: completenessScore is not a number")
	percent = round(float(score) * PERFECT_PERCENT, COMPLETENESS_PLACES)
	if run.status not in CLEAN | FOUND_ONE or (run.status in CLEAN) != (percent == PERFECT_PERCENT):
		raise ToolFailed(f"verifytypes exited {run.status} at {percent}%")
	return percent


def vulture_findings(run: ToolRun) -> int:
	"""vulture: one finding per line."""
	lines = [line for line in run.output.splitlines() if line.strip()]
	return counted("vulture", run, len(lines), FOUND_VULTURE)


TSC_ERROR = re.compile(r"\berror TS\d+:")


def tsc_errors(run: ToolRun) -> int:
	"""tsc --pretty false: one `error TSnnnn:` per diagnostic."""
	return counted("tsc", run, len(TSC_ERROR.findall(run.output)), FOUND_TSC)


def js_type_coverage(run: ToolRun) -> float:
	"""type-coverage --json-output: the share of identifiers with a known, non-any type, in %."""
	data = _json("type-coverage", run.output)
	correct = _field("type-coverage", data, "correctCount")
	total = _field("type-coverage", data, "totalCount")
	if not isinstance(correct, int) or not isinstance(total, int):
		raise ToolFailed("type-coverage: correctCount and totalCount must be integers")
	return PERFECT_PERCENT if total == 0 else round(correct * PERFECT_PERCENT / total, PERCENT_PLACES)


def biome_findings(run: ToolRun) -> int:
	"""biome lint --reporter=github --error-on-warnings: one `::error` or `::warning` line per diagnostic."""
	lines = [line for line in run.output.splitlines() if line.startswith(("::error", "::warning"))]
	return counted("biome", run, len(lines), FOUND_ONE)


XML_DECLARATION = re.compile(r"<\?xml[^>]*\?>")


def junit_testcases(text: str) -> int:
	"""The <testcase>s in one report file. `bench run-tests --junit-xml-output` writes one XML document per test
	category (IntegrationTestCase, FrappeTestCase, ERPNextTestSuite, ...) into the same file, so the documents are
	parsed together: their declarations dropped and the rest wrapped in one root."""
	root = ElementTree.fromstring(f"<reports>{XML_DECLARATION.sub('', text)}</reports>")
	return sum(1 for _ in root.iter("testcase"))


def junit_tests(directory: Path) -> int:
	"""Every <testcase> across the run's JUnit reports (junit-*.xml in the measure dir)."""
	reports = sorted(directory.glob("junit-*.xml"))
	if not reports:
		raise ToolFailed(f"tests: no junit-*.xml in {directory}")
	total = 0
	for report in reports:
		try:
			total += junit_testcases(report.read_text(encoding="utf-8", errors="replace"))
		except ElementTree.ParseError as error:
			raise ToolFailed(f"tests: {report.name} is not JUnit XML ({error})") from error
	return total


def scanned(directory: Path, key: str) -> int:
	data = _json("scan", (directory / "scan.json").read_text(encoding="utf-8"))
	value = _field("scan", data, key)
	if not isinstance(value, int):
		raise ToolFailed(f"scan: {key} is not an integer")
	return value


@dataclass(frozen=True)
class Metric:
	name: str
	direction: Direction
	phase: Phase
	measure: Callable[[Path], Number]
	meaning: str


def _run(name: str, parse: Callable[[ToolRun], Number]) -> Callable[[Path], Number]:
	return lambda directory: parse(read_run(directory, name))


def _scan(key: str) -> Callable[[Path], Number]:
	return lambda directory: scanned(directory, key)


METRICS: tuple[Metric, ...] = (
	Metric(
		"python_type_errors",
		"decrease",
		"fast",
		_run("basedpyright", lambda run: pyright_errors(run, tests=False)),
		"basedpyright --strict errors in the app's own modules and tools",
	),
	Metric(
		"python_test_type_errors",
		"decrease",
		"fast",
		_run("basedpyright", lambda run: pyright_errors(run, tests=True)),
		"basedpyright --strict errors in test modules",
	),
	Metric(
		"python_type_completeness",
		"increase",
		"fast",
		_run("verifytypes", type_completeness),
		"% of the package's public symbols with a known type (basedpyright --verifytypes)",
	),
	Metric(
		"python_dead_code",
		"decrease",
		"fast",
		_run("vulture", vulture_findings),
		"vulture findings at --min-confidence 80",
	),
	Metric(
		"js_type_errors",
		"decrease",
		"fast",
		_run("tsc", tsc_errors),
		"tsc --strict --checkJs errors in desk scripts",
	),
	Metric(
		"js_type_coverage",
		"increase",
		"fast",
		_run("type-coverage", js_type_coverage),
		"% of desk-script identifiers with a known type (type-coverage --strict)",
	),
	Metric(
		"js_lint", "decrease", "fast", _run("biome", biome_findings), "Biome lint diagnostics in desk scripts"
	),
	Metric(
		"suppressions",
		"decrease",
		"fast",
		_scan("suppressions"),
		"type: ignore, pyright: ignore, noqa, @ts-ignore/-expect-error/-nocheck, biome-ignore, eslint-disable",
	),
	Metric(
		"todo_unlinked",
		"decrease",
		"fast",
		_scan("todo_unlinked"),
		"TODO/FIXME/XXX with no tracking item after it in parentheses",
	),
	Metric("dry_todo", "decrease", "fast", _scan("dry_todo"), "TODO(dry) markers"),
	Metric(
		"doctype_test_gaps",
		"decrease",
		"fast",
		_scan("doctype_test_gaps"),
		"doctypes with a controller and no test_<doctype>.py beside it",
	),
	Metric("css_important", "decrease", "fast", _scan("css_important"), "!important in tracked stylesheets"),
	Metric(
		"css_raw_colours",
		"decrease",
		"fast",
		_scan("css_raw_colours"),
		"colour literals in stylesheets outside a custom-property definition (use Frappe's CSS variables)",
	),
	Metric("test_count", "increase", "slow", junit_tests, "tests in the run's JUnit reports"),
)


@dataclass(frozen=True)
class Verdict:
	name: str
	kind: Literal["seed", "unchanged", "improved", "regression"]
	old: Number | None
	current: Number


def judge(metric: Metric, old: Number | None, current: Number) -> Verdict:
	if old is None:
		return Verdict(metric.name, "seed", old, current)
	if current == old:
		return Verdict(metric.name, "unchanged", old, current)
	better = current > old if metric.direction == "increase" else current < old
	return Verdict(metric.name, "improved" if better else "regression", old, current)


def load_baseline(path: Path) -> dict[str, Number]:
	if not path.is_file():
		return {}
	data = _json("baseline", path.read_text(encoding="utf-8"))
	baseline: dict[str, Number] = {}
	for key, value in data.items():
		if not isinstance(value, int | float) or isinstance(value, bool):
			raise ToolFailed(f"baseline: {key} is not a number")
		baseline[key] = value
	unknown = sorted(set(baseline) - {metric.name for metric in METRICS})
	if unknown:
		raise ToolFailed(f"baseline: unknown metric(s) {', '.join(unknown)}")
	return baseline


def check(phase: Phase, directory: Path, baseline_path: Path, verdict_path: Path) -> int:
	baseline = load_baseline(baseline_path)
	verdicts: list[Verdict] = []
	for metric in METRICS:
		if metric.phase != phase:
			continue
		verdict = judge(metric, baseline.get(metric.name), metric.measure(directory))
		verdicts.append(verdict)
		print(
			f"ratchet {verdict.name}: {verdict.current} (baseline {verdict.old}) {verdict.kind}  [{metric.meaning}]"
		)
	with verdict_path.open("a", encoding="utf-8") as stream:
		for verdict in verdicts:
			stream.write(
				json.dumps({"name": verdict.name, "kind": verdict.kind, "current": verdict.current}) + "\n"
			)
	regressions = [verdict for verdict in verdicts if verdict.kind == "regression"]
	for verdict in regressions:
		print(f"RATCHET_REGRESSION {verdict.name} {verdict.old} -> {verdict.current}")
	return EXIT_REGRESSION if regressions else 0


def final(verdict_path: Path, baseline_path: Path) -> int:
	"""After every phase: a baseline that improved or was never seeded fails the run, with the baseline to commit."""
	load_baseline(baseline_path)  # refuses a baseline naming a metric that no longer exists
	measured: dict[str, Number] = {}
	stale: list[str] = []
	for line in verdict_path.read_text(encoding="utf-8").splitlines():
		record = _json("verdicts", line)
		name, kind, current = str(record.get("name")), str(record.get("kind")), record.get("current")
		if not isinstance(current, int | float):
			raise ToolFailed(f"verdicts: {name} has no number")
		measured[name] = current
		if kind in {"seed", "improved"}:
			stale.append(name)
	missing = [metric.name for metric in METRICS if metric.name not in measured]
	if missing:
		print(f"RATCHET_UNMEASURED {' '.join(missing)}")
		return EXIT_TOOL
	if not stale:
		print("ratchet: every baseline is current")
		return 0
	print(f"RATCHET_STALE {' '.join(stale)}: commit this as .ratchet-baseline.json")
	print("RATCHET_BASELINE_BEGIN")
	print(json.dumps({metric.name: measured[metric.name] for metric in METRICS}, indent="\t"))
	print("RATCHET_BASELINE_END")
	return EXIT_STALE


# ---- source scans: what no tool counts --------------------------------------------------------------------------
SUPPRESSION = re.compile(
	r"#\s*type:\s*ignore|#\s*pyright:\s*ignore|#\s*noqa|@ts-(?:ignore|expect-error|nocheck)|biome-ignore|eslint-disable"
)
TODO = re.compile(r"\b(?:TODO|FIXME|XXX)\b(?!\s*\()")
DRY_TODO = re.compile(r"\bTODO\(dry\)")
IMPORTANT = re.compile(r"!\s*important\b", re.IGNORECASE)
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(")
CUSTOM_PROPERTY = re.compile(r"^\s*--[\w-]+\s*:")
SOURCE_SUFFIXES = frozenset({".py", ".js", ".ts", ".vue", ".html", ".css", ".scss", ".less"})
STYLE_SUFFIXES = frozenset({".css", ".scss", ".less"})
SELF = "tools/ratchet.py"
SELF_TESTS = "tools/test_ratchet.py"


def scan_text(path: str, text: str) -> dict[str, int]:
	"""The counts one tracked file adds. The ratchet's own source and tests name the patterns, so they don't count."""
	counts = {"suppressions": 0, "todo_unlinked": 0, "dry_todo": 0, "css_important": 0, "css_raw_colours": 0}
	suffix = Path(path).suffix
	if path in {SELF, SELF_TESTS} or suffix not in SOURCE_SUFFIXES:
		return counts
	counts["suppressions"] = len(SUPPRESSION.findall(text))
	counts["todo_unlinked"] = len(TODO.findall(text))
	counts["dry_todo"] = len(DRY_TODO.findall(text))
	if suffix in STYLE_SUFFIXES:
		counts["css_important"] = len(IMPORTANT.findall(text))
		counts["css_raw_colours"] = sum(
			len(COLOUR.findall(line)) for line in text.splitlines() if not CUSTOM_PROPERTY.match(line)
		)
	return counts


def doctype_test_gaps(paths: Iterable[str]) -> int:
	"""Doctype folders (doctype/<name>/<name>.py) with no doctype/<name>/test_<name>.py."""
	tracked = set(paths)
	gaps = 0
	for path in tracked:
		parts = Path(path).parts
		if len(parts) >= 3 and parts[-3] == "doctype" and parts[-1] == f"{parts[-2]}.py":
			gaps += str(Path(path).with_name(f"test_{parts[-2]}.py")) not in tracked
	return gaps


def scan(root: Path, out: Path) -> int:
	listing = subprocess.run(
		["git", "-c", "safe.directory=*", "-C", str(root), "ls-files", "-z"],
		capture_output=True,
		check=True,
		text=True,
		timeout=60,
	).stdout
	paths = [
		path
		for path in listing.split("\0")
		if path and "/public/dist/" not in path and "node_modules/" not in path
	]
	totals = {"suppressions": 0, "todo_unlinked": 0, "dry_todo": 0, "css_important": 0, "css_raw_colours": 0}
	for path in paths:
		file = root / path
		if file.is_file():
			for key, value in scan_text(path, file.read_text(encoding="utf-8", errors="replace")).items():
				totals[key] += value
	out.write_text(
		json.dumps({**totals, "doctype_test_gaps": doctype_test_gaps(paths), "files": len(paths)}) + "\n"
	)
	return 0


def main(argv: list[str]) -> int:
	try:
		match argv:
			case ["check", ("fast" | "slow") as phase, directory, baseline, verdicts]:
				return check(phase, Path(directory), Path(baseline), Path(verdicts))
			case ["final", verdicts, baseline]:
				return final(Path(verdicts), Path(baseline))
			case ["scan", root, out]:
				return scan(Path(root), Path(out))
			case _:
				print(__doc__)
				return EXIT_USAGE
	except ToolFailed as error:
		print(f"RATCHET_TOOL_FAILED {error}")
		return EXIT_TOOL


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
