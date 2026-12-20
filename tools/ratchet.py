#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""One-way quality ratchets for a Frappe app (Frappe App Testing Standard → Ratchets).

Each metric is measured on every gate run and compared with the app's tracked `.ratchet-baseline.json`. A metric may
improve and may never regress (Code Quality and Testing → Gates and ratchets). The checkout is read-only in the gate,
so the gate never writes the baseline: an improvement, or a metric with no baseline yet, fails the run at its end with
the whole baseline to commit, printed between RATCHET_BASELINE_BEGIN and RATCHET_BASELINE_END. A regression fails at
once, in the tier that measured it. A metric at its best value (0, or 100%) is locked there.

    ratchet.py check <phase> <measure dir> <baseline> <verdict file> [<root>]
                                                                        judge one phase's metrics, append the verdicts;
                                                                        a regression lists its findings under it
    ratchet.py final <verdict file> <baseline> [failed]                 after the last phase: fail on stale baselines
                                                                        (`failed`: the run failed; judge nothing)
    ratchet.py scan <root> <out file> [<fork lines>]                    the source-scan metrics, from tracked files
    ratchet.py forklines <root> <base> <out file>                       a fork's own lines: its diff against base
    ratchet.py files <fork lines> <suffix> <all|added>                  the fork's files with that suffix, one a line
    ratchet.py forkcoverage <coverage json> <cwd> <app dir> <fork lines> fail on a fork line coverage missed
    ratchet.py failures <junit file>                                    the failing tests, <classname>.<name> a line
    ratchet.py tests <test file>...                                     each file's tests, `<module> <name>` a line

The measure dir holds each tool's raw output, under the names in METRICS; this script parses it, so the parsing is
unit-tested (tools/test_ratchet.py) and every tool's own exit status is checked against what it reported.

Fork mode (a soft fork of an upstream app; operator, 2026-12-14: "only diffed code gets checked"): with a
fork-lines.json in the measure dir, written by `forklines` from `git diff -U0 <base> HEAD`, every per-finding metric
counts only the findings on the fork's own lines (every line of a file the fork added, the added or changed lines of
an upstream file it modified), type completeness counts only the public symbols of the modules the fork added, and
the scans read only those lines and only the doctypes the fork added. Upstream's untouched code is never measured.
"""

from __future__ import annotations

import ast
import io
import json
import os
import re
import subprocess
import sys
import tokenize
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable, Iterable, Mapping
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


# ---- fork mode: a soft fork measures only its own lines ---------------------------------------------------------
FORK_LINES = "fork-lines.json"
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


@dataclass(frozen=True)
class Fork:
	"""The fork's own lines: repo-relative path → its added or changed line numbers, or None for a file it added."""

	root: str
	lines: dict[str, frozenset[int] | None]

	def relative(self, path: str) -> str:
		prefix = self.root.rstrip("/") + "/"
		return path[len(prefix) :] if path.startswith(prefix) else path.removeprefix("./")

	def owns(self, path: str, line: int | None) -> bool:
		"""Whether a finding at `path` (absolute or repo-relative) and 1-based `line` is on a fork line."""
		relative = self.relative(path)
		if relative not in self.lines:
			return False
		owned = self.lines[relative]
		return owned is None or (line is not None and line in owned)

	def added(self) -> list[str]:
		return sorted(path for path, owned in self.lines.items() if owned is None)


def parse_diff(text: str) -> dict[str, list[int] | None]:
	"""`git diff -U0 --no-renames --diff-filter=AM`: path → the new side's added lines, or None for a new file."""
	lines: dict[str, list[int] | None] = {}
	path: str | None = None
	new = False
	for line in text.splitlines():
		if line.startswith("diff --git "):
			path, new = None, False
		elif line.startswith("new file mode"):
			new = True
		elif line.startswith("+++ "):
			target = line[4:]
			path = target[2:] if target.startswith("b/") else None
			if path is not None:
				lines[path] = None if new else []
		elif path is not None and (owned := lines[path]) is not None and (hunk := HUNK.match(line)):
			start = int(hunk.group(1))
			count = 1 if hunk.group(2) is None else int(hunk.group(2))
			owned.extend(range(start, start + count))
	return lines


def fork_lines(root: Path, base: str, out: Path) -> int:
	diff = subprocess.run(
		[
			"git",
			"-c",
			"safe.directory=*",
			"-C",
			str(root),
			"diff",
			"-U0",
			"--no-renames",
			"--no-color",
			"--diff-filter=AM",
			f"{base}..HEAD",
		],
		capture_output=True,
		check=True,
		text=True,
		timeout=120,
	).stdout
	out.write_text(json.dumps({"root": str(root), "base": base, "lines": parse_diff(diff)}) + "\n")
	return 0


def read_fork(path: Path) -> Fork:
	data = _json("fork lines", path.read_text(encoding="utf-8"))
	root, lines = data.get("root"), data.get("lines")
	if not isinstance(root, str) or not is_object(lines):
		raise ToolFailed("fork lines: needs a root and lines")
	owned: dict[str, frozenset[int] | None] = {}
	for name, value in lines.items():
		if value is None:
			owned[name] = None
		elif is_array(value) and all(isinstance(item, int) for item in value):
			owned[name] = frozenset(item for item in value if isinstance(item, int))
		else:
			raise ToolFailed(f"fork lines: {name} is not a list of line numbers")
	return Fork(root, owned)


def load_fork(directory: Path) -> Fork | None:
	"""The measure dir's fork lines, or None for an app measured whole."""
	path = directory / FORK_LINES
	return read_fork(path) if path.is_file() else None


def fork_files(fork: Fork, suffix: str, which: Literal["all", "added"]) -> list[str]:
	paths = fork.added() if which == "added" else sorted(fork.lines)
	return [path for path in paths if path.endswith(suffix) and not unscanned(path)]


def missed_fork_lines(report: dict[str, object], cwd: Path, app_dir: Path, fork: Fork) -> list[str]:
	"""`coverage json`'s missed lines and branches on the fork's own lines, as path:line. A report path is relative to
	the directory coverage ran in (or absolute) and is matched to the fork's repo-relative paths through the bench's
	copy of the app. A branch counts when the line it leaves is a fork line."""
	files = _field("coverage", report, "files")
	if not is_object(files):
		raise ToolFailed("coverage: files is not an object")
	app = os.path.normpath(app_dir)
	missed: list[str] = []
	for name, measured in files.items():
		path = os.path.normpath(name if os.path.isabs(name) else os.path.join(cwd, name))
		if not path.startswith(app + os.sep) or not is_object(measured):
			continue
		relative = path[len(app) + 1 :]
		lines = measured.get("missing_lines", [])
		branches = measured.get("missing_branches", [])
		numbers = {line for line in lines if isinstance(line, int)} if is_array(lines) else set[int]()
		for branch in branches if is_array(branches) else list[object]():
			start = branch[0] if is_array(branch) and branch else None
			if isinstance(start, int):
				numbers.add(start)
		missed += [f"{relative}:{line}" for line in sorted(numbers) if fork.owns(relative, line)]
	return missed


def fork_coverage(report: Path, cwd: Path, app_dir: Path, fork: Fork) -> int:
	missed = missed_fork_lines(_json("coverage", report.read_text(encoding="utf-8")), cwd, app_dir, fork)
	for place in missed:
		print(f"UNCOVERED {place}")
	print(f"fork coverage: {len(missed)} fork lines or branches missed")
	return 1 if missed else 0


def module_name(path: str) -> str:
	"""app/app/store.py → app.app.store; a package's __init__.py → the package."""
	return ".".join(Path(path).with_suffix("").parts).removesuffix(".__init__")


def diagnostic_line(item: dict[str, object]) -> int | None:
	"""A basedpyright diagnostic's 1-based start line, if it has one."""
	start = item.get("range")
	start = start.get("start") if is_object(start) else None
	line = start.get("line") if is_object(start) else None
	return line + 1 if isinstance(line, int) else None


def pyright_errors(run: ToolRun, tests: bool, fork: Fork | None = None) -> int:
	"""basedpyright --outputjson: the error diagnostics in app modules (tests=False) or in test modules."""
	data = _json("basedpyright", run.output)
	diagnostics = _field("basedpyright", data, "generalDiagnostics")
	if not is_array(diagnostics):
		raise ToolFailed("basedpyright: generalDiagnostics is not a list")
	errors = [
		(str(item.get("file", "")), diagnostic_line(item))
		for item in diagnostics
		if is_object(item) and item.get("severity") == "error"
	]
	counted("basedpyright", run, len(errors), FOUND_ONE)
	return sum(
		1 for path, line in errors if is_test_path(path) == tests and (fork is None or fork.owns(path, line))
	)


def type_completeness(run: ToolRun, fork: Fork | None = None) -> float:
	"""basedpyright --verifytypes --outputjson: the share of the package's public symbols with a known type, in %.
	In fork mode, the share among the exported symbols of the modules the fork added."""
	data = _json("verifytypes", run.output)
	exported_symbols(data)
	if fork is not None:
		if run.status not in CLEAN | FOUND_ONE:
			raise ToolFailed(f"verifytypes exited {run.status}")
		return fork_completeness(data, fork)
	score = _field("verifytypes", data, "typeCompleteness", "completenessScore")
	if not isinstance(score, int | float):
		raise ToolFailed("verifytypes: completenessScore is not a number")
	percent = round(float(score) * PERFECT_PERCENT, COMPLETENESS_PLACES)
	if run.status not in CLEAN | FOUND_ONE or (run.status in CLEAN) != (percent == PERFECT_PERCENT):
		raise ToolFailed(f"verifytypes exited {run.status} at {percent}%")
	return percent


def exported_symbols(data: dict[str, object]) -> int:
	"""How many public symbols verifytypes found in the package (known, ambiguous or unknown type).

	None at all means verifytypes never read the package (not importable from the checkout, no py.typed, a
	failing import). Its 0 is then no measurement, so the run ends as a failed tool with verifytypes' own
	diagnostics rather than seeding a 0 (zephyrex_core run 883 and bookings run 1006 both read 0.0).
	"""
	counts = _field("verifytypes", data, "typeCompleteness", "exportedSymbolCounts")
	if not is_object(counts):
		raise ToolFailed("verifytypes: exportedSymbolCounts is not an object")
	total = 0
	for kind in ("withKnownType", "withAmbiguousType", "withUnknownType"):
		count = counts.get(kind)
		if not isinstance(count, int):
			raise ToolFailed(f"verifytypes: exportedSymbolCounts.{kind} is not a whole number")
		total += count
	if total == 0:
		diagnostics = data.get("generalDiagnostics")
		messages = [
			str(diagnostic.get("message", "")).splitlines()[0]
			for diagnostic in (diagnostics if is_array(diagnostics) else [])
			if is_object(diagnostic) and diagnostic.get("message")
		][:3]
		reason = "; ".join(messages) or "no diagnostics"
		raise ToolFailed(f"verifytypes found no public symbols in the package: {reason}")
	return total


def fork_completeness(data: dict[str, object], fork: Fork) -> float:
	symbols = _field("verifytypes", data, "typeCompleteness", "symbols")
	if not is_array(symbols):
		raise ToolFailed("verifytypes: symbols is not a list")
	modules = tuple(f"{module_name(path)}." for path in fork_files(fork, ".py", "added"))
	ours = [
		symbol.get("isTypeKnown") is True
		for symbol in symbols
		if is_object(symbol)
		and symbol.get("isExported") is True
		and str(symbol.get("name", "")).startswith(modules)
	]
	if not ours:
		return PERFECT_PERCENT
	return round(sum(ours) * PERFECT_PERCENT / len(ours), COMPLETENESS_PLACES)


def owned_findings(lines: list[str], pattern: re.Pattern[str], fork: Fork | None) -> list[str]:
	"""The findings (one a line) on the fork's own lines; `pattern` captures each finding's path and line."""
	if fork is None:
		return lines
	owned: list[str] = []
	for line in lines:
		found = pattern.search(line)
		if found and fork.owns(found.group(1), int(found.group(2))):
			owned.append(line)
	return owned


VULTURE_AT = re.compile(r"^(.+?):(\d+): ")


def vulture_findings(run: ToolRun, fork: Fork | None = None) -> int:
	"""vulture: one finding per line."""
	lines = [line for line in run.output.splitlines() if line.strip()]
	counted("vulture", run, len(lines), FOUND_VULTURE)
	return len(owned_findings(lines, VULTURE_AT, fork))


TSC_ERROR = re.compile(r"\berror TS\d+:")
TSC_AT = re.compile(r"^(.+?)\((\d+),\d+\): error TS\d+:")


def tsc_errors(run: ToolRun, fork: Fork | None = None) -> int:
	"""tsc --pretty false: one `error TSnnnn:` per diagnostic."""
	total = counted("tsc", run, len(TSC_ERROR.findall(run.output)), FOUND_TSC)
	if fork is None:
		return total
	errors = [line for line in run.output.splitlines() if TSC_ERROR.search(line)]
	return len(owned_findings(errors, TSC_AT, fork))


def js_type_coverage(run: ToolRun) -> float:
	"""type-coverage --json-output: the share of identifiers with a known, non-any type, in %."""
	data = _json("type-coverage", run.output)
	correct = _field("type-coverage", data, "correctCount")
	total = _field("type-coverage", data, "totalCount")
	if not isinstance(correct, int) or not isinstance(total, int):
		raise ToolFailed("type-coverage: correctCount and totalCount must be integers")
	return PERFECT_PERCENT if total == 0 else round(correct * PERFECT_PERCENT / total, PERCENT_PLACES)


BIOME_AT = re.compile(r"\bfile=([^,:]+),line=(\d+)")


def biome_findings(run: ToolRun, fork: Fork | None = None) -> int:
	"""biome lint --reporter=github --error-on-warnings: one `::error` or `::warning` line per diagnostic."""
	lines = [line for line in run.output.splitlines() if line.startswith(("::error", "::warning"))]
	counted("biome", run, len(lines), FOUND_ONE)
	return len(owned_findings(lines, BIOME_AT, fork))


# ---- a regressed metric's own findings ---------------------------------------------------------------------------
# Printed under its RATCHET_REGRESSION line, so a log read from its end shows which findings a regressed metric has
# (inventory run 1364: js_lint 30 -> 31, with no Biome diagnostic among the last lines; FDM, 2026-12-16). Each is
# `path:line: rule message`; at most FINDINGS_SHOWN of one metric, since the gate's whole list is printed above.
FINDINGS_SHOWN = 40
TSC_FINDING = re.compile(r"^(?P<path>.+?)\((?P<line>\d+),\d+\): error (?P<rule>TS\d+): (?P<message>.*)$")
BIOME_FINDING = re.compile(
	r"^::\w+ title=(?P<rule>[^,]*),file=(?P<path>[^,]+),line=(?P<line>\d+)[^:]*::(?P<message>.*)$"
)
VULTURE_FINDING = re.compile(r"^(?P<path>.+?):(?P<line>\d+): (?P<message>.*)$")


def finding(path: str, line: int | None, rule: str, message: str) -> str:
	"""One finding as the gate prints it: `path:line: rule message`, the message's first line only."""
	first = message.splitlines()[0] if message else ""
	return f"{path}:{'?' if line is None else line}: {rule} {first}".rstrip()


def pyright_listing(run: ToolRun, tests: bool, fork: Fork | None = None) -> list[str]:
	"""The error diagnostics pyright_errors counts, one finding each."""
	diagnostics = _field("basedpyright", _json("basedpyright", run.output), "generalDiagnostics")
	listed: list[str] = []
	for item in diagnostics if is_array(diagnostics) else []:
		if not is_object(item) or item.get("severity") != "error":
			continue
		path, line = str(item.get("file", "")), diagnostic_line(item)
		if is_test_path(path) == tests and (fork is None or fork.owns(path, line)):
			listed.append(finding(path, line, str(item.get("rule", "")), str(item.get("message", ""))))
	return listed


def pattern_listing(
	lines: Iterable[str], pattern: re.Pattern[str], rule: str, fork: Fork | None
) -> list[str]:
	"""Each counted line as a finding; a line the pattern doesn't read is kept as it is (outside fork mode)."""
	listed: list[str] = []
	for text in lines:
		found = pattern.match(text)
		if found is None:
			if fork is None:
				listed.append(text)
			continue
		path, line = found.group("path"), int(found.group("line"))
		if fork is None or fork.owns(path, line):
			named = found.groupdict().get("rule") or rule
			listed.append(finding(path, line, named, found.group("message")))
	return listed


def tsc_listing(run: ToolRun, fork: Fork | None = None) -> list[str]:
	lines = [line for line in run.output.splitlines() if TSC_ERROR.search(line)]
	return pattern_listing(lines, TSC_FINDING, "tsc", fork)


def biome_listing(run: ToolRun, fork: Fork | None = None) -> list[str]:
	lines = [line for line in run.output.splitlines() if line.startswith(("::error", "::warning"))]
	return pattern_listing(lines, BIOME_FINDING, "biome", fork)


def vulture_listing(run: ToolRun, fork: Fork | None = None) -> list[str]:
	lines = [line for line in run.output.splitlines() if line.strip()]
	return pattern_listing(lines, VULTURE_FINDING, "vulture", fork)


def completeness_listing(run: ToolRun, fork: Fork | None = None) -> list[str]:
	"""verifytypes: each public symbol without a fully known type (compliance lost 0.04 points and could not see which
	symbol to type; FDM, 2026-12-16), at the place of the first diagnostic that explains it, with that one's first line."""
	report = _json("verifytypes", run.output).get("typeCompleteness")
	symbols = report.get("symbols") if is_object(report) else None
	added = fork_files(fork, ".py", "added") if fork is not None else []
	modules = tuple(f"{module_name(path)}." for path in added) if fork is not None else ("",)
	listed: list[str] = []
	for symbol in symbols if is_array(symbols) else []:
		if not is_object(symbol) or symbol.get("isExported") is not True:
			continue
		name = str(symbol.get("name", ""))
		known, ambiguous = symbol.get("isTypeKnown") is True, symbol.get("isTypeAmbiguous") is True
		if (known and not ambiguous) or not name.startswith(modules):
			continue
		diagnostics = symbol.get("diagnostics")
		notes = [item for item in (diagnostics if is_array(diagnostics) else []) if is_object(item)]
		# A missing docstring leaves no type unknown, yet basedpyright often lists it first.
		reasons = [
			item for item in notes if not str(item.get("message", "")).startswith("No docstring found")
		]
		nothing: dict[str, object] = {}
		first = next(iter(reasons or notes), nothing)
		path, line = str(first.get("file", name)), diagnostic_line(first)
		message = str(first.get("message", ""))
		described = f"{name}: {message}" if message else name
		listed.append(finding(path, line, "ambiguous" if known else "unknown", described))
	return listed


def type_coverage_listing(run: ToolRun, _fork: Fork | None = None) -> list[str]:
	"""type-coverage --detail: each identifier without a known type (its JSON lines count from 0)."""
	data = _json("type-coverage", run.output)
	listed: list[str] = []
	for value in data.values():
		for item in value if is_array(value) else []:
			if is_object(item) and "filePath" in item:
				line = item.get("line")
				number = line + 1 if isinstance(line, int) else None
				listed.append(finding(str(item["filePath"]), number, "untyped", str(item.get("text", ""))))
	return listed


XML_DECLARATION = re.compile(r"<\?xml[^>]*\?>")


def junit_testcases(text: str) -> int:
	"""The <testcase>s in one report file. `bench run-tests --junit-xml-output` writes one XML document per test
	category (IntegrationTestCase, FrappeTestCase, ERPNextTestSuite, ...) into the same file, so the documents are
	parsed together: their declarations dropped and the rest wrapped in one root."""
	root = ElementTree.fromstring(f"<reports>{XML_DECLARATION.sub('', text)}</reports>")
	return sum(1 for _ in root.iter("testcase"))


def defined_tests(path: Path) -> list[str]:
	"""The tests a test module defines, as `<module> <name>`: every test_* method of a class in it, and every
	top-level test_* function that takes no arguments.

	A top-level test_* with parameters is a helper the module's tests call, not a test a runner collects
	there: upstream health's `def test_appointment_reschedule(self, appointment)` counted as TEST_NOT_RUN
	under the old `^\\s*def test_` grep (FDM, 2026-12-16). Functions nested in a function are never tests.
	So a pytest test taking fixtures at the top level is not checked against the report; one in a class is.
	"""
	try:
		tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
	except SyntaxError as error:
		raise ToolFailed(f"tests: {path} does not parse: {error.msg}") from error
	names: list[str] = []
	for node in tree.body:
		if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test_"):
			arguments = node.args
			taken = arguments.posonlyargs or arguments.args or arguments.kwonlyargs
			if not taken and arguments.vararg is None and arguments.kwarg is None:
				names.append(node.name)
		elif isinstance(node, ast.ClassDef):
			methods = [item for item in node.body if isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef)]
			names += [method.name for method in methods if method.name.startswith("test_")]
	return [f"{path.stem} {name}" for name in sorted(set(names))]


def junit_failures(text: str) -> list[str]:
	"""The failed or errored testcases of one report file (every document in it), as <classname>.<name>."""
	try:
		root = ElementTree.fromstring(f"<reports>{XML_DECLARATION.sub('', text)}</reports>")
	except ElementTree.ParseError as error:
		raise ToolFailed(f"failures: not JUnit XML ({error})") from error
	return [
		f"{case.get('classname')}.{case.get('name')}"
		for case in root.iter("testcase")
		if case.find("failure") is not None or case.find("error") is not None
	]


def junit_tests(directory: Path) -> int:
	"""Every <testcase> across the run's JUnit reports (junit-*.xml in the measure dir). The whole suite, in fork
	mode too: upstream's tests run and count in full."""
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
	findings: Callable[[Path], list[str]] | None = None


def _run(name: str, parse: Callable[[ToolRun, Fork | None], Number]) -> Callable[[Path], Number]:
	return lambda directory: parse(read_run(directory, name), load_fork(directory))


def _list(name: str, parse: Callable[[ToolRun, Fork | None], list[str]]) -> Callable[[Path], list[str]]:
	return lambda directory: parse(read_run(directory, name), load_fork(directory))


def _scan(key: str) -> Callable[[Path], Number]:
	return lambda directory: scanned(directory, key)


METRICS: tuple[Metric, ...] = (
	Metric(
		"python_type_errors",
		"decrease",
		"fast",
		_run("basedpyright", lambda run, fork: pyright_errors(run, tests=False, fork=fork)),
		"basedpyright --strict errors in the app's own modules and tools",
		_list("basedpyright", lambda run, fork: pyright_listing(run, tests=False, fork=fork)),
	),
	Metric(
		"python_test_type_errors",
		"decrease",
		"fast",
		_run("basedpyright", lambda run, fork: pyright_errors(run, tests=True, fork=fork)),
		"basedpyright --strict errors in test modules",
		_list("basedpyright", lambda run, fork: pyright_listing(run, tests=True, fork=fork)),
	),
	Metric(
		"python_type_completeness",
		"increase",
		"fast",
		_run("verifytypes", type_completeness),
		"% of the package's public symbols with a known type (basedpyright --verifytypes)",
		_list("verifytypes", completeness_listing),
	),
	Metric(
		"python_dead_code",
		"decrease",
		"fast",
		_run("vulture", vulture_findings),
		"vulture findings at --min-confidence 80",
		_list("vulture", vulture_listing),
	),
	Metric(
		"js_type_errors",
		"decrease",
		"fast",
		_run("tsc", tsc_errors),
		"tsc --strict --checkJs errors in desk scripts",
		_list("tsc", tsc_listing),
	),
	Metric(
		"js_type_coverage",
		"increase",
		"fast",
		_run("type-coverage", lambda run, _fork: js_type_coverage(run)),
		"% of desk-script identifiers with a known type (type-coverage --strict)",
		_list("type-coverage", type_coverage_listing),
	),
	Metric(
		"js_lint",
		"decrease",
		"fast",
		_run("biome", biome_findings),
		"Biome lint diagnostics in desk scripts",
		_list("biome", biome_listing),
	),
	Metric(
		"suppressions",
		"decrease",
		"fast",
		_scan("suppressions"),
		"type: ignore, pyright: ignore, noqa, @ts-ignore/-expect-error/-nocheck, biome-ignore, eslint-disable",
	),
	Metric(
		"python_explicit_any",
		"decrease",
		"fast",
		_scan("python_explicit_any"),
		"uses of typing's Any in Python code (an error silenced with Any is moved, not fixed); imports don't count",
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


# A metric whose measuring changed gets a new method number. The baseline records each metric's method under
# METHODS_KEY; a baseline value measured by an older method (or with no record: method 1) is not judged against the
# new one but reseeded (rc 9, the value printed), with no hand edit. Method 2 of python_type_completeness: verifytypes
# reads the bench's install (nhw f8249e2); before it, a baseline could hold 100.0 for a package never read (webshop
# and insights against 64.8 and 30.8; FDM, 2026-12-16).
METHODS_KEY = "methods"
METHODS: dict[str, int] = {"python_type_completeness": 2}


def load_methods(path: Path) -> dict[str, int]:
	"""The method each metric's baseline value was measured by, as the baseline records it (absent: method 1)."""
	if not path.is_file():
		return {}
	recorded = _json("baseline", path.read_text(encoding="utf-8")).get(METHODS_KEY)
	if recorded is None:
		return {}
	if not is_object(recorded):
		raise ToolFailed(f"baseline: {METHODS_KEY} is not an object")
	methods: dict[str, int] = {}
	names = {metric.name for metric in METRICS}
	for key, value in recorded.items():
		if key not in names or not isinstance(value, int) or isinstance(value, bool):
			raise ToolFailed(f"baseline: {METHODS_KEY}.{key} is not a metric's method number")
		methods[key] = value
	return methods


def load_baseline(path: Path) -> dict[str, Number]:
	if not path.is_file():
		return {}
	data = _json("baseline", path.read_text(encoding="utf-8"))
	load_methods(path)
	baseline: dict[str, Number] = {}
	for key, value in data.items():
		if key == METHODS_KEY:
			continue
		if not isinstance(value, int | float) or isinstance(value, bool):
			raise ToolFailed(f"baseline: {key} is not a number")
		baseline[key] = value
	unknown = sorted(set(baseline) - {metric.name for metric in METRICS})
	if unknown:
		raise ToolFailed(f"baseline: unknown metric(s) {', '.join(unknown)}")
	return baseline


def regressed_findings(metric: Metric, directory: Path, root: str = "") -> list[str]:
	"""A regressed metric's own findings to print under its RATCHET_REGRESSION line, paths relative to root."""
	if metric.findings is None:
		return []
	prefix = root.rstrip("/") + "/" if root else ""
	listed = [text.removeprefix(prefix) for text in metric.findings(directory)]
	count = str(len(listed))
	if len(listed) > FINDINGS_SHOWN:
		count = f"the first {FINDINGS_SHOWN} of {count} (all are listed above)"
	return [f"RATCHET_FINDINGS {metric.name}: {count}", *(f"  {text}" for text in listed[:FINDINGS_SHOWN])]


def check(phase: Phase, directory: Path, baseline_path: Path, verdict_path: Path, root: str = "") -> int:
	baseline, methods = load_baseline(baseline_path), load_methods(baseline_path)
	verdicts: list[Verdict] = []
	for metric in METRICS:
		if metric.phase != phase:
			continue
		old = baseline.get(metric.name)
		was, now = methods.get(metric.name, 1), METHODS.get(metric.name, 1)
		if old is not None and was != now:
			print(f"ratchet {metric.name}: baseline {old} is from method {was}; reseeded by method {now}")
			old = None
		verdict = judge(metric, old, metric.measure(directory))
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
	by_name = {metric.name: metric for metric in METRICS}
	for verdict in regressions:
		print(f"RATCHET_REGRESSION {verdict.name} {verdict.old} -> {verdict.current}")
		for text in regressed_findings(by_name[verdict.name], directory, root):
			print(text)
	return EXIT_REGRESSION if regressions else 0


def baseline_block(measured: Mapping[str, object]) -> str:
	"""The baseline to commit, as printed: every metric with its number, in METRICS order, then the methods record.

	A block missing a metric, or holding one that is not a metric, is never printed: committed, it would unseed that
	metric or carry a name load_baseline refuses.
	"""
	names = [metric.name for metric in METRICS]
	missing = [name for name in names if not isinstance(measured.get(name), int | float)]
	unknown = sorted(set(measured) - set(names))
	if missing or unknown:
		raise ToolFailed(f"baseline block: missing {missing or 'none'}, unknown {unknown or 'none'}")
	block: dict[str, object] = {name: measured[name] for name in names}
	block[METHODS_KEY] = dict(METHODS)
	return json.dumps(block, indent="\t")


def final(verdict_path: Path, baseline_path: Path, run_failed: bool = False) -> int:
	"""After every phase: a baseline that improved or was never seeded fails the run, with the baseline to commit.

	When the run already failed (run_failed), its counts are partial: failed or errored tests move test_count, and a
	phase may have stopped early. Nothing is judged stale and no baseline is printed; the run's own failure stands.
	"""
	load_baseline(baseline_path)  # refuses a baseline naming a metric that no longer exists
	if run_failed:
		print("ratchet: the run failed, so its counts are partial; no baseline is judged or printed")
		return 0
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
	block = baseline_block(measured)
	print(f"RATCHET_STALE {' '.join(stale)}: commit this as .ratchet-baseline.json")
	print("RATCHET_BASELINE_BEGIN")
	print(block)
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
	if suffix != ".py":  # a Python file's are counted by todo_lines, which tells a comment from code
		counts["todo_unlinked"] = len(TODO.findall(text))
	counts["dry_todo"] = len(DRY_TODO.findall(text))
	if suffix in STYLE_SUFFIXES:
		counts["css_important"] = len(IMPORTANT.findall(text))
		counts["css_raw_colours"] = sum(
			len(COLOUR.findall(line)) for line in text.splitlines() if not CUSTOM_PROPERTY.match(line)
		)
	return counts


def explicit_any_lines(path: str, text: str) -> list[int]:
	"""The line of each use of the name Any in a Python file. Read from its tokens, so the word in a comment, a
	docstring or any other string doesn't count, and neither does the import that brings the name in."""
	lines: list[int] = []
	first = ""
	try:
		for token in tokenize.generate_tokens(io.StringIO(text).readline):
			if token.type in {tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT}:
				first = ""
			elif token.type == tokenize.NAME:
				first = first or token.string
				if token.string == "Any" and first not in {"from", "import"}:
					lines.append(token.start[0])
	except (tokenize.TokenError, SyntaxError) as error:
		raise ToolFailed(f"scan: {path} does not tokenize: {error}") from error
	return lines


def todo_lines(path: str, text: str) -> list[int]:
	"""The line of each unlinked TODO, FIXME or XXX in a Python file's comments and docstrings. Read from its tokens,
	so a name (Kind.TODO) or a value ("XXX", the code for no currency) doesn't count."""
	lines: list[int] = []
	between = {tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT}
	starts = True
	try:
		for token in tokenize.generate_tokens(io.StringIO(text).readline):
			if token.type == tokenize.COMMENT or (token.type == tokenize.STRING and starts):
				for found in TODO.finditer(token.string):
					lines.append(token.start[0] + token.string.count("\n", 0, found.start()))
			if token.type == tokenize.NEWLINE:
				starts = True
			elif token.type not in between:
				starts = False
	except (tokenize.TokenError, SyntaxError) as error:
		raise ToolFailed(f"scan: {path} does not tokenize: {error}") from error
	return lines


def doctype_test_gaps(paths: Iterable[str], controllers: Iterable[str] | None = None) -> int:
	"""Doctype folders (doctype/<name>/<name>.py) with no doctype/<name>/test_<name>.py. With `controllers` (a fork's
	added files), only those doctypes count; their tests are looked for among all of `paths`."""
	tracked = set(paths)
	gaps = 0
	for path in tracked if controllers is None else set(controllers):
		parts = Path(path).parts
		if len(parts) >= 3 and parts[-3] == "doctype" and parts[-1] == f"{parts[-2]}.py":
			gaps += str(Path(path).with_name(f"test_{parts[-2]}.py")) not in tracked
	return gaps


def owned_text(path: str, text: str, fork: Fork) -> str:
	"""The fork's own lines of a file: the whole file it added, only its changed lines of an upstream file."""
	owned = fork.lines.get(path)
	if owned is None:
		return text if path in fork.lines else ""
	return "\n".join(line for number, line in enumerate(text.splitlines(), 1) if number in owned)


def type_checking_names(tree: ast.Module) -> set[str]:
	"""The names a module binds only under `if TYPE_CHECKING:`, so they don't exist when the app runs."""
	names: set[str] = set()
	for block in tree.body:
		if isinstance(block, ast.If) and ast.unparse(block.test) in {"TYPE_CHECKING", "typing.TYPE_CHECKING"}:
			for node in block.body:
				if isinstance(node, ast.Import | ast.ImportFrom):
					names |= {(alias.asname or alias.name).split(".")[0] for alias in node.names}
				elif isinstance(node, ast.ClassDef):
					names.add(node.name)
	return names


def hook_names(text: str) -> set[str]:
	"""Every dotted path a hooks.py names."""
	return {
		node.value
		for node in ast.walk(ast.parse(text))
		if isinstance(node, ast.Constant) and isinstance(node.value, str) and "." in node.value
	}


def unreadable_hooks(path: str, text: str, hooks: set[str]) -> list[str]:
	"""The functions in this file that a hook names and whose signature can't be read when the app runs. Frappe calls
	inspect.signature on a document event's handler, which looks its annotations up; a name imported only under
	TYPE_CHECKING raises NameError there, so saving the document fails (Frappe Inventory, 2026-12-20)."""
	module = path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
	if not any(hook.startswith(f"{module}.") for hook in hooks):
		return []
	tree = ast.parse(text)
	if any(isinstance(node, ast.ImportFrom) and node.module == "__future__" for node in tree.body):
		return []
	missing = type_checking_names(tree)
	found: list[str] = []
	for node in tree.body:
		if not isinstance(node, ast.FunctionDef) or f"{module}.{node.name}" not in hooks:
			continue
		arguments = [
			*node.args.posonlyargs,
			*node.args.args,
			*node.args.kwonlyargs,
			node.args.vararg,
			node.args.kwarg,
		]
		annotations = [node.returns, *(argument.annotation for argument in arguments if argument)]
		used = {
			name.id
			for annotation in annotations
			if annotation
			for name in ast.walk(annotation)
			if isinstance(name, ast.Name)
		}
		found.extend(f"{path}:{node.lineno}: {node.name} uses {name}" for name in sorted(used & missing))
	return found


# Built output, installed packages and vendored third-party code (unmodified copies, e.g. public/js/vendor/) are
# not the app's source: the scans, tsc, type-coverage and Biome all skip them.
UNSCANNED = ("/public/dist/", "/node_modules/", "/vendor/")


def unscanned(path: str) -> bool:
	return any(skip in f"/{path}" for skip in UNSCANNED)


def scan(root: Path, out: Path, fork: Fork | None = None) -> int:
	listing = subprocess.run(
		["git", "-c", "safe.directory=*", "-C", str(root), "ls-files", "-z"],
		capture_output=True,
		check=True,
		text=True,
		timeout=60,
	).stdout
	paths = [path for path in listing.split("\0") if path and not unscanned(path)]
	totals = {"suppressions": 0, "todo_unlinked": 0, "dry_todo": 0, "css_important": 0, "css_raw_colours": 0}
	explicit_any = 0
	for path in paths:
		file = root / path
		if file.is_file():
			text = file.read_text(encoding="utf-8", errors="replace")
			if file.suffix == ".py" and (fork is None or path in fork.lines):
				uses = explicit_any_lines(path, text)
				explicit_any += sum(1 for line in uses if fork is None or fork.owns(path, line))
				notes = [] if path in {SELF, SELF_TESTS} else todo_lines(path, text)
				totals["todo_unlinked"] += sum(1 for line in notes if fork is None or fork.owns(path, line))
			if fork is not None:
				text = owned_text(path, text, fork)
			for key, value in scan_text(path, text).items():
				totals[key] += value
	modules = [path for path in paths if path.endswith(".py") and (root / path).is_file()]
	sources = {path: (root / path).read_text(encoding="utf-8", errors="replace") for path in modules}
	hooks = {
		name for path, text in sources.items() if Path(path).name == "hooks.py" for name in hook_names(text)
	}
	unreadable = [line for path, text in sources.items() for line in unreadable_hooks(path, text, hooks)]
	if unreadable:
		raise ToolFailed(
			"scan: a hook's annotations name an import that exists only under TYPE_CHECKING, so Frappe fails to read"
			" its signature; add `from __future__ import annotations` or quote the annotation:\n"
			+ "\n".join(unreadable)
		)
	gaps = doctype_test_gaps(paths, None if fork is None else fork.added())
	counts = {**totals, "python_explicit_any": explicit_any, "doctype_test_gaps": gaps, "files": len(paths)}
	out.write_text(json.dumps(counts) + "\n")
	return 0


def main(argv: list[str]) -> int:
	try:
		match argv:
			case ["check", ("fast" | "slow") as phase, directory, baseline, verdicts]:
				return check(phase, Path(directory), Path(baseline), Path(verdicts))
			case ["check", ("fast" | "slow") as phase, directory, baseline, verdicts, root]:
				return check(phase, Path(directory), Path(baseline), Path(verdicts), root)
			case ["final", verdicts, baseline]:
				return final(Path(verdicts), Path(baseline))
			case ["final", verdicts, baseline, "failed"]:
				return final(Path(verdicts), Path(baseline), run_failed=True)
			case ["scan", root, out]:
				return scan(Path(root), Path(out))
			case ["scan", root, out, lines]:
				return scan(Path(root), Path(out), read_fork(Path(lines)))
			case ["forklines", root, base, out]:
				return fork_lines(Path(root), base, Path(out))
			case ["files", lines, suffix, ("all" | "added") as which]:
				for path in fork_files(read_fork(Path(lines)), suffix, which):
					print(path)
				return 0
			case ["forkcoverage", report, cwd, app_dir, lines]:
				return fork_coverage(Path(report), Path(cwd), Path(app_dir), read_fork(Path(lines)))
			case ["tests", *files] if files:
				for test in sorted({test for file in files for test in defined_tests(Path(file))}):
					print(test)
				return 0
			case ["failures", report]:
				for test in junit_failures(Path(report).read_text(encoding="utf-8", errors="replace")):
					print(test)
				return 0
			case _:
				print(__doc__)
				return EXIT_USAGE
	except ToolFailed as error:
		print(f"RATCHET_TOOL_FAILED {error}")
		return EXIT_TOOL


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
