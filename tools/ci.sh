#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# The whole gate in ONE throwaway container: the Forgejo workflow runs it on every push and pull request
# (.forgejo/workflows/ci.yml), and tools/runner-ci.sh runs the same script in a podman container on a build runner
# while iterating. Runs as root inside the official ERPNext image the workflow pins. Steps, each stopping the gate:
#   1. lint: the gate's files against frappe-devtools at DEVTOOLS_REF (sync_app check), ruff format --check and ruff
#      check (pyproject.toml's settings), the ratchet's own tests, and its source scans (suppressions, unlinked
#      TODOs, TODO(dry), doctypes without tests, !important, raw stylesheet colours);
#   2. services: MariaDB and Redis inside the container (the runners have no service containers);
#   3. apps: frappe and erpnext at prod's commits, payments at prod's commit, the app's required apps (DEPS) at their
#      pinned commits, this checkout;
#   4. ratchets (fast tier): basedpyright --strict errors (app and tests apart), --verifytypes completeness, vulture
#      dead code, and the desk .js under tsc --strict --checkJs, type-coverage --strict and Biome against
#      tools/types/frappe.d.ts, each judged against the tracked .ratchet-baseline.json by tools/ratchet.py: none may
#      regress (operator, 2026-12-14: the full ratchet regime of the foundry system and the frameworks, full type
#      coverage). The test count is judged after the tests. A baseline that improved or was never seeded fails the
#      run at its very end, after everything else has run, with the whole baseline to commit printed;
#   5. install: a fresh site with erpnext, payments, the DEPS and this app;
#   6. migrate: twice, and the second run must change nothing the app owns (fixtures converge);
#   7. tests: every unit and integration test, with branch coverage of the app's code, while the site is served on
#      its host_name (http://<SITE>:<SITE_PORT>, the name in /etc/hosts) for PDF renders. The gate fails unless tests
#      ran, every `def test_…` in the tree is in the JUnit report, and coverage is 100% (a line may be excluded
#      only with `# pragma: no cover` and the reason beside it). Patches and doctype dashboards are outside
#      coverage, as frappe's own run omits them; each patch module must be imported by its dotted name in a test;
#   8. uninstall: the app comes off the site and leaves none of its doctypes, prefixed fields or their stored settings values behind.
# Every slow command runs under a time limit and prints its own timestamped line first, so a stalled run ends in
# minutes with `STEP_TIMEOUT <step>:<command>` (rc 10) and the log names where it stopped.
# A limit stops a hang; it is not a speed check. Forgejo's `small` runner has the lowest CPU weight on a busy host, and
# there new-site took 11.5 to 15 minutes on 2026-12-10 and passed 1200 s on 2026-12-14 (run 14), so each limit is
# set at about twice the slowest run seen there.
# Copied from frappe-payment-moneris's tools/ci.sh (b29b9b5) and extended for the App Map's rule 20.
#
# A copy sets only the knobs below (APP, MODULE, PREFIX, SITE, DEPS, RUNTIME_PIP, TEST_PIP, PURE_TESTS, SETUP_HOOK,
# FIXTURE_GEN, DEVTOOLS_REF, and the soft-fork knobs UPSTREAM_BASE, LINT_PATHS, FRONTEND_DIR, KNOWN_UPSTREAM_FAILURES)
# and changes nothing else; lint holds every other line to frappe-devtools' copy at DEVTOOLS_REF.
#
# usage (in the job container, from the checkout): bash tools/ci.sh
{
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# --- the app's knobs -----------------------------------------------------------------------------------------------
APP=payment_helcim
MODULE="Payment Helcim"
# The app's custom-field prefix (with its underscore), or empty for an app that adds no prefixed fields: the uninstall
# check then reads the module's fields and doctypes only.
PREFIX=
SITE=helcim.test
# The app's required_apps beyond frappe, erpnext and payments, in install order, one "name url sha" per entry: each is
# fetched at depth 1 by its full commit id, installed --no-deps, and installed on the site before the app. Zephyrex
# apps come from https://git.zephyrex.dev/Zephyrex/<repo>.git, at the commit prod runs (or the batch pins).
DEPS=()
# The runtime requirements the app and its DEPS declare (pyproject dependencies), which their --no-deps installs
# leave out: one exact pin per entry at the version prod's env runs, `name==x.y.z`. Frappe CRM needs twilio==8.5.0.
RUNTIME_PIP=()
# Packages only the tests need (fakes of outside services and the like), never the app's runtime dependencies: one
# exact pin per entry, `name==x.y.z` (extras allowed, `name[extra]==x.y.z`), installed beside the test tools.
TEST_PIP=()
# A pure test suite (no frappe import, plain pytest functions, parametrize allowed) as a repo-relative directory, or
# empty for none. It runs after the site tests in the bench's env, under the same rc file; its coverage is combined
# with the site tests' and the floor applies to the combined data (Testing Standard: a pure suite counting through a
# combined report). Proven in crm_deal_desk 481a06d and three more of Frappe Dealer Sales' apps.
PURE_TESTS=tests
# A repo-relative script the gate runs as root twice, or empty for none: `services` once MariaDB and Redis answer, and
# `site` once the site is installed, each under a time limit, with SITE, BENCH_DIR, DB_PORT and REDIS_PORT in its
# environment. For test infrastructure only (fake outside services, host names, test settings), never app setup a real
# install wouldn't do. Proven by idempotent_importer's tools/ci-setup.sh.
SETUP_HOOK=
# A repo-relative fixture generator, or empty for none: lint runs `python3 <generator> <dir>`, which must write the
# fixtures it generates into <dir> under their tracked names; any of them that differs from $APP/fixtures/ fails the
# gate with FIXTURE_DRIFT (rc 2). The checkout is read-only, so a generator never writes in place here.
FIXTURE_GEN=
# The upstream commit a soft fork sits on (its merge-base with upstream), or empty for an app of our own, measured
# whole. Set, the ratchets measure only the fork's own lines, `git diff -U0 <UPSTREAM_BASE>..HEAD` (tools/ratchet.py,
# fork mode; operator, 2026-12-14: "only diffed code gets checked"): every line of a file the fork added and the
# added or changed lines of an upstream file it modified; type completeness scores the modules the fork added, and
# doctype test gaps count the doctypes it added. Every test still runs, upstream's included, and the test count is the
# whole run's. It moves only in the commit that merges upstream, to the new merge-base. A fork's workflow checks out
# with fetch-depth 0 so the base is in the history. Proven in frappe-webshop 993a2a43 (as FORK_BASE). The coverage
# floor then holds for the fork's own lines in the app's measured modules, and only the patches the fork added need
# a test.
UPSTREAM_BASE=
# The repo-relative Python files lint checks, or empty for every tracked file. A soft fork lists the files it wrote:
# upstream formats with its own ruff settings and release.
LINT_PATHS=()
# A repo-relative frontend directory built with `yarn install --frozen-lockfile && yarn build` in the bench's copy of
# the app (the checkout is read-only), or empty for none; a failed build fails the gate (FRONTEND_BUILD_FAILED, rc 2).
# For a fork whose Vue frontend builds only beside apps/frappe (frappe-crm f6c511f).
FRONTEND_DIR=
# Upstream tests that also fail at upstream's own base, one "<module>.<Class>.<test> <evidence>" per entry (evidence:
# the upstream commit and the failing run), or empty. A listed test may fail without failing the gate and is printed as
# KNOWN_UPSTREAM_FAILURE; an unlisted failure stands. For a soft fork only; never for an app's own tests.
KNOWN_UPSTREAM_FAILURES=()
# The frappe-devtools commit (full id) whose app/ tree this gate's files must match, or empty only in the reference
# app itself before devtools holds its files. Lint fetches it over https and runs `sync_app check` on the checkout:
# any file that differs from the reference outside this knob block fails the gate (REFERENCE_DRIFT, rc 2). The fix is
# `python3 -m devtools.sync_app sync <checkout>` at that commit, never a hand edit.
DEVTOOLS_REF=eba7b060c85127bc36dd71d8d00f6cd4f457da7b
# --------------------------------------------------------------------------------------------------------------------
BENCH_DIR=/home/frappe/frappe-bench
DB_ROOT_PASSWORD=ci-root
JUNIT="$BENCH_DIR/sites/$APP-junit.xml"
PURE_JUNIT="$BENCH_DIR/sites/$APP-pure-junit.xml"
PYTEST_VERSION=9.2.0
LOG="$BENCH_DIR/$APP-tests.log"
RUFF_VERSION=0.17.4
BASEDPYRIGHT_VERSION=1.40.2
VULTURE_VERSION=2.16
TYPES_BOTO3_VERSION=1.44.23
VULTURE_MIN_CONFIDENCE=80
PNPM_VERSION=12.29.0
# The ratchet's tool outputs and verdicts, and the bench's own Python (3.14) that runs tools/ratchet.py.
QUALITY=/tmp/quality
RATCHET="$BENCH_DIR/env/bin/python $ROOT/tools/ratchet.py"
BASELINE="$ROOT/.ratchet-baseline.json"
# measure <name> <seconds> <command…>: run a checker under a time limit, saving its output and exit status for
# tools/ratchet.py to judge. A checker's findings are not the gate's failure; ratchet.py fails the gate on a
# regression or a tool that crashed. It is limit() with the timestamp line kept out of the saved output, which a
# parser reads whole (nhw-ratchet-2: the line broke basedpyright's JSON).
measure() {
	local name="$1" seconds="$2" status=0
	shift 2
	echo "   $(date -u +%T) $STEP:$name"
	# `|| status=$?` keeps a checker's findings (a non-zero exit) from ending the gate under set -e.
	timeout -k 15 "$seconds" "$@" > "$QUALITY/$name.out" 2>"$QUALITY/$name.err" || status=$?
	if [ "$status" = 124 ] || [ "$status" = 137 ]; then
		echo "STEP_TIMEOUT $STEP:$name after ${seconds}s"
		echo "== RESULT rc=10 $(date -u +%T)"
		exit 10
	fi
	echo "$status" > "$QUALITY/$name.rc"
	echo "$name: exit $(cat "$QUALITY/$name.rc"), $(wc -l < "$QUALITY/$name.out") lines"
}
# The gate reads the commit's tracked files only, straight from the checkout: on a runner that is the app's main
# checkout, mounted read-only (Git and Commits → No snapshots), so nothing here writes into it.
tracked() { git -c safe.directory='*' -C "$ROOT" ls-files -z -- "$@"; }
COVERAGE_SPEC="coverage>=7.10,<8"  # 7.10 is the first release that measures Python 3.14
DB_WAIT_SECONDS=180  # a loaded runner's disk can keep a fresh mariadbd starting for over a minute
# The Forgejo job has its own network; a build runner shares the host's, so runner-ci.sh moves these into the
# runner job's granted port block.
DB_PORT="${DB_PORT:-3306}"
REDIS_PORT="${REDIS_PORT:-6379}"
# The optional desk check (runner-ci.sh sets DESK_PORT for an app with tools/desk-check/; never on Forgejo): how long
# bench serve may take to listen, and how long the runner's browser may take.
DESK_PORT="${DESK_PORT:-}"
DESK_START_SECONDS=120
DESK_WAIT_SECONDS=900
# The site is served here while the tests run (6380 on Forgejo): a PDF render fetches the page's /assets from the
# site's host_name, and a refused connection fails the render while a missing asset is ignored (lending run 613,
# bookings 207bd78: plutoprint "Cannot read http://bookings.test/assets/…"). Upstream's CI does the same, with an
# /etc/hosts line and host_name http://test_site:8000. It is stopped before the desk check, which reuses the port on
# a build runner, so the desk always starts from a server of its own.
SITE_PORT="$((REDIS_PORT + 1))"
SITE_START_SECONDS=120

# prod-frappe's pins, read from NetBox SI 188's instance extensions (frappe ext 269, erpnext ext 270, payments
# ext 272) on 2026-12-08. Move these with prod: a bench green on other commits is not deploy proof.
FRAPPE_REF=5cd95b920cbf849abe4064a8f83b882d2f9f4ff2   # v16.62.2
FRAPPE_VERSION=16.62.2
ERPNEXT_REF=76df2a3f07707d8741862b28f2dfa18078763580  # v16.62.0
ERPNEXT_VERSION=16.62.0
PAYMENTS_REF=cca07d9f9392e2ea0e521c5975151db9e4b6c321

STEP=start
step() { STEP="$1"; echo "== $1 $(date -u +%T)"; }

# limit <seconds> <label> <command…>: prints a timestamped line, runs the command under a time limit, and ends the
# gate with STEP_TIMEOUT when the limit passes. On the Forgejo runner (VM 73194, cpuunits 1) runs 87, 88 and 89
# went silent for 55 minutes in the apps step and died at the job's 60-minute limit with no step named.
limit() {
	local seconds="$1" label="$2" rc=0
	shift 2
	echo "   $(date -u +%T) $STEP:$label"
	timeout -k 15 "$seconds" "$@" || rc=$?
	if [ "$rc" = 124 ] || [ "$rc" = 137 ]; then
		echo "STEP_TIMEOUT $STEP:$label after ${seconds}s"
		if declare -F timeout_dump >/dev/null; then timeout_dump || true; fi
		echo "== RESULT rc=10 $(date -u +%T)"
		exit 10
	fi
	return "$rc"
}
as_frappe() { su frappe -s /bin/bash -c "cd $BENCH_DIR && $*"; }
# as_frappe under a limit.
frappe_limit() {
	local seconds="$1" label="$2"
	shift 2
	limit "$seconds" "$label" su frappe -s /bin/bash -c "cd $BENCH_DIR && $*"
}

# The prebuilt Frappe CI image (ci.yml; Runners, card z3/387) carries the tool envs under /opt/ci and the bench at
# prod's pins. Each is used only when it is there at exactly the version pinned here; otherwise the gate builds it as
# on the plain ERPNext image. image_pip <venv> <name==version>: the venv has that exact package.
image_pip() { [ -x "$1/bin/pip" ] && "$1/bin/pip" freeze --all 2>/dev/null | grep -qixF "$2"; }

# One app at one commit into apps/<name>, fetched at depth 1 by its commit id, as the bench's own user.
fetch_app() {
	local name="$1" url="$2" ref="$3"
	frappe_limit 300 "fetch $name" "rm -rf apps/$name && git init --quiet apps/$name &&
		git -C apps/$name fetch --quiet --depth 1 $url $ref &&
		git -C apps/$name checkout --quiet FETCH_HEAD"
}

# The gate image is the official ERPNext image digest in ci.yml (the r3 prod-parity image was withdrawn by the
# operator, 2026-12-14). Its copy of an app, if it isn't the release prod runs, is replaced wholesale (never copied
# over: files only the newer release has would stay behind and be imported), by a depth-1 git fetch of the pinned
# commit: never an archive, zip or bundle download (Forgejo serves none).
pin_app() {
	local name="$1" ref="$2" version="$3" have
	have="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$BENCH_DIR/apps/$name/$name/__init__.py")"
	if [ "$have" = "$version" ]; then
		echo "$name $have (the image's, prod's release)"
		return
	fi
	echo "$name $have in the image; replacing with $version ($ref)"
	fetch_app "$name" "https://github.com/frappe/$name" "$ref"
	refetched=1
}
refetched=0

# A count on the site. `bench execute` prints nothing when the result is falsy, so an empty answer from a call that
# succeeded is 0; a call that fails prints COUNT_FAILED, which no comparison with a number accepts.
site_count() {
	local out
	out="$(as_frappe "bench --site $SITE execute frappe.db.count --kwargs \"$1\"")" || { echo COUNT_FAILED; return; }
	out="$(printf '%s\n' "$out" | tail -1)"
	echo "${out:-0}"
}

# Custom Fields whose fieldname starts with the app's prefix, counted exactly. A LIKE filter can't do this: in
# `nhw_%` the `_` is a wildcard, so a short prefix also counts other apps' fields (supplier_incentives' `sup_%`
# matched `supplier…` fields: 12 rows for 8 fields). The names come back as JSON and are matched literally.
# prefixed_fields <prefix> [module]: with a module, only the fields tagged with it.
prefixed_fields() {
	local out filters=""
	[ -z "${2:-}" ] || filters=", 'filters': {'module': '$2'}"
	out="$(as_frappe "bench --site $SITE execute frappe.get_all --kwargs \"{'doctype': 'Custom Field', 'pluck': 'fieldname', 'limit_page_length': 0$filters}\"")" || { echo COUNT_FAILED; return; }
	# grep finds nothing on a clean site and exits 1; under pipefail that would end the gate, so `|| true`.
	{ printf '%s\n' "$out" | grep -oE "\"$1[A-Za-z0-9_]*\"" || true; } | wc -l
}

# Stored values of Single doctypes whose field starts with the app's prefix, matched literally as above. Deleting a
# Custom Field never removes its value from tabSingles (custom_field.py has no Singles handling), so a settings
# value the app wrote outlives the uninstall unless before_uninstall deletes it (Frappe Inventory, 2026-12-14).
prefixed_singles() {
	local out
	out="$(as_frappe "bench --site $SITE execute frappe.db.sql --args \"['select field from \\\`tabSingles\\\`']\"")" || { echo COUNT_FAILED; return; }
	{ printf '%s\n' "$out" | grep -oE "\"$1[A-Za-z0-9_]*\"" || true; } | wc -l
}

step lint
LINT=/tmp/lint
if image_pip /opt/ci/lint "ruff==$RUFF_VERSION"; then
	LINT=/opt/ci/lint
	echo "ruff $RUFF_VERSION: the image's"
else
	limit 300 "ruff venv" bash -c "python3 -m venv $LINT && $LINT/bin/pip install --quiet 'ruff==$RUFF_VERSION'"
fi
lint_files=('*.py')
[ "${#LINT_PATHS[@]}" -eq 0 ] || lint_files=("${LINT_PATHS[@]}")
(cd "$ROOT" && tracked "${lint_files[@]}" | xargs -0 "$LINT/bin/ruff" format --check --no-cache &&
	tracked "${lint_files[@]}" | xargs -0 "$LINT/bin/ruff" check --no-cache)
if [ -n "$DEVTOOLS_REF" ]; then
	[[ "$DEVTOOLS_REF" =~ ^[0-9a-f]{40}$ ]] || { echo "DEVTOOLS_REF_NOT_PINNED $DEVTOOLS_REF"; exit 2; }
	rm -rf /tmp/devtools && git init --quiet /tmp/devtools
	limit 300 "fetch devtools" bash -c "git -C /tmp/devtools fetch --quiet --depth 1 \
		https://git.zephyrex.dev/Zephyrex/frappe-devtools.git $DEVTOOLS_REF &&
		git -C /tmp/devtools checkout --quiet FETCH_HEAD" || { echo "DEVTOOLS_FETCH_FAILED $DEVTOOLS_REF"; exit 2; }
	(cd /tmp/devtools && limit 60 "reference check" "$BENCH_DIR/env/bin/python" -m devtools.sync_app check "$ROOT") ||
		{ echo "REFERENCE_DRIFT: the files above differ from frappe-devtools $DEVTOOLS_REF (sync_app sync)"; exit 2; }
	echo "reference: matches frappe-devtools $DEVTOOLS_REF"
else
	echo "reference: DEVTOOLS_REF is empty, the gate's files were not checked against frappe-devtools"
fi
rm -rf "$QUALITY" && mkdir -p "$QUALITY"
(cd "$ROOT/tools" && limit 120 "ratchet tests" "$BENCH_DIR/env/bin/python" -m unittest discover -s . -p 'test_*.py') ||
	{ echo "RATCHET_SELF_TEST failed"; exit 2; }
# UPSTREAM_BASE writes the fork's own lines (fork-lines.json in the measure dir, which turns on ratchet.py's fork mode
# for every metric), and the scans read only those.
scan_fork=()
if [ -n "$UPSTREAM_BASE" ]; then
	limit 120 "fork lines" $RATCHET forklines "$ROOT" "$UPSTREAM_BASE" "$QUALITY/fork-lines.json" ||
		{ echo "RATCHET_UPSTREAM_BASE $UPSTREAM_BASE: no diff from it (is it in the checkout's history?)"; exit 2; }
	scan_fork=("$QUALITY/fork-lines.json")
	echo "fork lines: $($RATCHET files "$QUALITY/fork-lines.json" "" all | wc -l) files since $UPSTREAM_BASE"
fi
limit 120 "ratchet scan" $RATCHET scan "$ROOT" "$QUALITY/scan.json" "${scan_fork[@]}" ||
	{ echo "RATCHET_SCAN failed"; exit 2; }
echo "scan: $(cat "$QUALITY/scan.json")"
if [ -n "$FIXTURE_GEN" ]; then
	rm -rf /tmp/fixtures-gen && mkdir -p /tmp/fixtures-gen
	limit 120 "fixture generator" python3 "$ROOT/$FIXTURE_GEN" /tmp/fixtures-gen
	generated=0
	for fixture in /tmp/fixtures-gen/*; do
		[ -e "$fixture" ] || continue
		generated=$((generated + 1))
		cmp -s "$fixture" "$ROOT/$APP/fixtures/${fixture##*/}" ||
			{ echo "FIXTURE_DRIFT $APP/fixtures/${fixture##*/} differs from $FIXTURE_GEN's output"; exit 2; }
	done
	[ "$generated" -gt 0 ] || { echo "FIXTURE_DRIFT $FIXTURE_GEN wrote nothing into its output directory"; exit 2; }
	echo "fixtures: $generated generated, all match $APP/fixtures"
fi

step services
# The runners have no IPv6 egress, and Debian's mirrors answer AAAA first.
if command -v mariadbd >/dev/null && command -v redis-server >/dev/null; then
	echo "services: the image's $(mariadbd --version | head -1), $(redis-server --version | head -1)"
else
	echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4
	limit 300 "apt-get update" apt-get update -qq
	# The redirect sits inside the command, so limit's own lines (the timestamp, STEP_TIMEOUT) still reach the log.
	limit 600 "apt-get install" bash -c \
		"DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends mariadb-server redis-server >/dev/null"
fi
mkdir -p /run/mysqld && chown mysql:mysql /run/mysqld
cat > /etc/mysql/conf.d/frappe.cnf <<CNF
[mysqld]
port = $DB_PORT
bind-address = 127.0.0.1
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci
skip-character-set-client-handshake
# A throwaway CI database needs no durability. On gigabyte's raidz3 HDDs, 15 concurrent jobs each fsyncing every
# InnoDB commit stalled new-site past 2400 s (Runners, 2026-12-15): flush about once a second, no doublewrite or
# binlog, and the working set in memory.
innodb_flush_log_at_trx_commit = 0
innodb_doublewrite = 0
skip-log-bin
innodb_buffer_pool_size = 512M
CNF
mysqld_safe >/dev/null 2>&1 &
# Redis writes its snapshot in its working directory, so it starts in a writable one (Bench Gotchas).
(cd /tmp && redis-server --port "$REDIS_PORT" --bind 127.0.0.1 --save "" --daemonize yes >/dev/null)
# mariadb-admin --wait retries only a refused connection: once mariadbd has its socket open but is still starting,
# the handshake times out (errno 110) and it gives up at once. So the gate retries every failure itself, up to the
# deadline, and shows the server's error log when it never answers.
db_deadline=$((SECONDS + DB_WAIT_SECONDS))
until mariadb-admin --connect-timeout=10 --silent ping 2>/dev/null; do
	if [ "$SECONDS" -ge "$db_deadline" ]; then
		echo "services: MariaDB did not answer within ${DB_WAIT_SECONDS}s"
		tail -50 /var/log/mysql/error.log 2>/dev/null || true
		exit 1
	fi
	sleep 2
done
mariadb -e "ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD('$DB_ROOT_PASSWORD') OR unix_socket; FLUSH PRIVILEGES;"
# The ping above uses the socket; the bench logs in over TCP (db_host 127.0.0.1). A login that hangs there (a host
# lookup the container cannot answer) would otherwise surface only as new-site's 2400 s timeout with nothing printed.
limit 60 "tcp login" env MYSQL_PWD="$DB_ROOT_PASSWORD" mariadb -h 127.0.0.1 -P "$DB_PORT" -uroot --connect-timeout=20 --skip-column-names -e "select 'tcp login: ok'"
# On any later STEP_TIMEOUT: where the stalled command got to, what the database was doing, and the host's load.
timeout_dump() {
	echo "--- timeout dump $(date -u +%T)"
	echo "loadavg: $(cat /proc/loadavg)"
	grep -v '^#' /etc/resolv.conf 2>/dev/null | sed 's/^/resolv: /'
	tail -40 "$BENCH_DIR/new-site.log" 2>/dev/null | sed 's/^/new-site: /'
	timeout 20 mariadb -e "SHOW FULL PROCESSLIST" 2>&1 | sed 's/^/db: /'
	tail -20 /var/log/mysql/error.log 2>/dev/null | sed 's/^/db-err: /'
	echo "--- end dump"
}
# The site's name answers on loopback, for its host_name (SITE_PORT).
printf '127.0.0.1 %s\n' "$SITE" >> /etc/hosts
echo "hosts: $SITE -> 127.0.0.1"
setup_hook() {
	[ -n "$SETUP_HOOK" ] || return 0
	limit 600 "setup $1" env SITE="$SITE" BENCH_DIR="$BENCH_DIR" DB_PORT="$DB_PORT" REDIS_PORT="$REDIS_PORT" \
		bash "$ROOT/$SETUP_HOOK" "$1"
}
setup_hook services

step apps
pin_app frappe "$FRAPPE_REF" "$FRAPPE_VERSION"
pin_app erpnext "$ERPNEXT_REF" "$ERPNEXT_VERSION"
# Everything under apps/ is written by the frappe user, the owner of the image's bench. A recursive chown of apps/
# afterwards would copy every file of the image's apps up into the container layer (711 MB and 30 minutes in D state
# on a busy runner, Frappe Vehicles on 58138, 2026-12-09).
if [ "$(git -c safe.directory='*' -C "$BENCH_DIR/apps/payments" rev-parse HEAD 2>/dev/null)" = "$PAYMENTS_REF" ]; then
	echo "payments $PAYMENTS_REF (the image's)"
else
	fetch_app payments https://github.com/frappe/payments "$PAYMENTS_REF"
	refetched=1
fi
dep_names=()
for dep in "${DEPS[@]}"; do
	read -r dep_name dep_url dep_ref <<<"$dep"
	[[ "$dep_ref" =~ ^[0-9a-f]{40}$ ]] || { echo "DEP_NOT_PINNED $dep"; exit 2; }
	fetch_app "$dep_name" "$dep_url" "$dep_ref"
	dep_names+=("$dep_name")
done
as_frappe "mkdir -p apps/$APP"
# The bench installs the app from its own apps/ directory, inside this throwaway container.
tracked | tar -C "$ROOT" --null -T - -cf - | as_frappe "tar -C apps/$APP -xf -"
# The prebuilt image installed all three editable at these commits (its bench-freeze.txt); a refetch reinstalls.
if [ "$refetched" = 0 ] && [ -f /home/frappe/bench-freeze.txt ] &&
	[ "$(as_frappe "env/bin/python -c 'import payments; print(payments.__file__)'" 2>/dev/null)" = \
		"$BENCH_DIR/apps/payments/payments/__init__.py" ]; then
	echo "frappe, erpnext and payments: installed in the image"
else
	frappe_limit 900 "pip frappe erpnext payments" "env/bin/pip install --quiet -e apps/frappe -e apps/erpnext -e apps/payments"
fi
for dep_name in "${dep_names[@]}"; do
	frappe_limit 300 "pip $dep_name" "env/bin/pip install --quiet --no-deps -e apps/$dep_name"
done
frappe_limit 300 "pip $APP" "env/bin/pip install --quiet --no-deps -e apps/$APP"
if [ "${#RUNTIME_PIP[@]}" -gt 0 ]; then
	runtime_pip="" runtime_names=""
	for pin in "${RUNTIME_PIP[@]}"; do
		[[ "$pin" =~ ^([A-Za-z0-9_.-]+)(\[[A-Za-z0-9_,.-]+\])?==[A-Za-z0-9_.+!-]+$ ]] || { echo "RUNTIME_PIP_NOT_PINNED $pin"; exit 2; }
		runtime_pip+=" '$pin'"
		runtime_names+="${runtime_names:+|}${BASH_REMATCH[1]}"
	done
	# As prod's bench installs an app's declared requirements: the pinned package, and what it needs, from pip.
	frappe_limit 300 "pip runtime" "env/bin/pip install --quiet$runtime_pip"
	echo "RUNTIME_PIP: $(as_frappe "env/bin/pip freeze --all" | grep -iE "^($runtime_names)==" | paste -sd' ' -)"
fi
test_pip=""
test_tools="unittest-xml-reporting|coverage"
for pin in "${TEST_PIP[@]}"; do
	[[ "$pin" =~ ^([A-Za-z0-9_.-]+)(\[[A-Za-z0-9_,.-]+\])?==[A-Za-z0-9_.+!-]+$ ]] || { echo "TEST_PIP_NOT_PINNED $pin"; exit 2; }
	test_pip+=" '$pin'"
	test_tools+="|${BASH_REMATCH[1]}"
done
if [ -n "$PURE_TESTS" ]; then
	test_pip+=" pytest==$PYTEST_VERSION"
	test_tools+="|pytest"
fi
# frappe's own test dev-dependencies, at frappe v16's pins (its pyproject's dev group): frappe.tests' freeze_time
# imports freezegun, so without them an app's test discovery dies before any test runs (health, rc 4). The frappe-ci
# -3 image lacks them; they come out of this line once Runners' -4 image carries them (FDM, 2026-12-16).
FRAPPE_TEST_DEPS="'freezegun==1.5.5' 'hypothesis==6.77.0' 'responses==0.23.1' 'Faker==18.10.1'"
test_tools+="|freezegun|hypothesis|responses|Faker"
frappe_limit 300 "pip test tools" "env/bin/pip install --quiet unittest-xml-reporting==3.2.0 '$COVERAGE_SPEC' $FRAPPE_TEST_DEPS$test_pip"
# pip runs quietly, so one line records what the test tools resolved to.
echo "TEST_TOOLS: $(as_frappe "env/bin/pip freeze --all" | grep -iE "^($test_tools)==" | paste -sd' ' -)"
printf '%s\n' frappe erpnext payments "${dep_names[@]}" "$APP" > "$BENCH_DIR/sites/apps.txt"
as_frappe "bench set-config -g db_host 127.0.0.1 && bench set-config -gp db_port $DB_PORT"
for key in redis_cache redis_queue redis_socketio; do
	as_frappe "bench set-config -g $key redis://127.0.0.1:$REDIS_PORT"
done
# The image keeps its built assets beside sites/ (a volume); email rendering reads sites/assets/assets.json.
as_frappe "ln -sfn $BENCH_DIR/assets sites/assets"

# FRONTEND_DIR builds the app's frontend in the bench's copy of the app, as the bench's user: a Vue frontend that
# resolves ../../frappe builds only beside apps/frappe (crm-ci-1: UNLOADABLE_DEPENDENCY from a copy outside the bench).
# The build writes into the copy, never the checkout.
if [ -n "$FRONTEND_DIR" ]; then
	step frontend
	echo "node $(as_frappe "node --version" 2>/dev/null || echo missing), yarn $(as_frappe "yarn --version" 2>/dev/null || echo missing)"
	frappe_limit 900 "yarn install" "cd apps/$APP/$FRONTEND_DIR && yarn install --frozen-lockfile --silent" ||
		{ echo "FRONTEND_BUILD_FAILED yarn install"; exit 2; }
	frappe_limit 1200 "yarn build" "cd apps/$APP/$FRONTEND_DIR && NODE_OPTIONS=--max-old-space-size=3072 yarn build" ||
		{ echo "FRONTEND_BUILD_FAILED yarn build"; exit 2; }
	echo "frontend: built"
	# Component tests: vitest --run when the frontend has a vitest config or a `test` script; a failure fails the gate
	# (FRONTEND_TESTS_FAILED, rc 2). Under UPSTREAM_BASE only the fork's own test files run (none: nothing runs).
	front="$BENCH_DIR/apps/$APP/$FRONTEND_DIR"
	if compgen -G "$front/vitest.config.*" >/dev/null ||
		as_frappe "cd apps/$APP/$FRONTEND_DIR && node -e 'process.exit(require(\"./package.json\").scripts?.test ? 0 : 1)'"; then
		vitest_files=()
		if [ -n "$UPSTREAM_BASE" ]; then
			mapfile -t vitest_files < <($RATCHET files "$QUALITY/fork-lines.json" "" all |
				grep -E "^$FRONTEND_DIR/.*\.(test|spec)\.[cm]?[jt]sx?$" | sed "s#^$FRONTEND_DIR/##")
		fi
		if [ -n "$UPSTREAM_BASE" ] && [ "${#vitest_files[@]}" -eq 0 ]; then
			echo "frontend tests: the fork adds or changes none"
		else
			frappe_limit 900 "vitest" "cd apps/$APP/$FRONTEND_DIR && yarn vitest --run ${vitest_files[*]}" ||
				{ echo "FRONTEND_TESTS_FAILED"; exit 2; }
			echo "frontend tests: passed"
		fi
	fi
fi

step ratchets
# Python: every module the app ships and its tools, tests included, resolving frappe and erpnext from the bench's own
# environment; then the share of public symbols with a known type (--verifytypes needs the package's py.typed).
# types-boto3[s3] types the boto3 S3 client for apps that use it; type checking only, never installed in the bench.
# The extra is its own package, types-boto3-s3: an image venv without it leaves every S3 client Any, so the image's
# venv counts only with both (work_evidence's storage.client(), FDM 2026-12-15).
TYPES=/tmp/types
if image_pip /opt/ci/types "basedpyright==$BASEDPYRIGHT_VERSION" && image_pip /opt/ci/types "vulture==$VULTURE_VERSION" &&
	image_pip /opt/ci/types "types-boto3==$TYPES_BOTO3_VERSION" &&
	/opt/ci/types/bin/pip freeze --all 2>/dev/null | grep -qi '^types-boto3-s3=='; then
	TYPES=/opt/ci/types
	echo "basedpyright $BASEDPYRIGHT_VERSION, vulture $VULTURE_VERSION, types-boto3 $TYPES_BOTO3_VERSION: the image's"
else
	limit 300 "quality venv" bash -c "python3 -m venv $TYPES && $TYPES/bin/pip install --quiet 'basedpyright==$BASEDPYRIGHT_VERSION' 'vulture==$VULTURE_VERSION' 'types-boto3[s3]==$TYPES_BOTO3_VERSION'"
fi
[ -f "$ROOT/$APP/py.typed" ] || { echo "RATCHET_NO_PY_TYPED $APP/py.typed is missing"; exit 2; }
cd "$ROOT"
# UPSTREAM_BASE hands basedpyright, vulture, tsc and Biome the fork's files only (an added file whole, a modified
# upstream file for its changed lines: ratchet.py counts only findings on fork lines), and type-coverage the desk
# scripts the fork added. verifytypes still reads the package; ratchet.py scores the fork's added modules.
fork_py=() fork_js=() fork_js_added=()
if [ -n "$UPSTREAM_BASE" ]; then
	mapfile -t fork_py < <($RATCHET files "$QUALITY/fork-lines.json" .py all)
	mapfile -t fork_js < <($RATCHET files "$QUALITY/fork-lines.json" .js all)
	mapfile -t fork_js_added < <($RATCHET files "$QUALITY/fork-lines.json" .js added)
	echo "fork: ${#fork_py[@]} Python files, ${#fork_js[@]} desk scripts (${#fork_js_added[@]} added)"
fi
# fork_tsconfig <out> <file…>: the reference tsconfig narrowed to the frappe types and the given scripts.
fork_tsconfig() {
	local out="$1" list="\"$ROOT/tools/types/*.d.ts\"" file
	shift
	for file in "$@"; do list+=", \"$ROOT/$file\""; done
	printf '{"extends": "%s", "include": [%s], "exclude": []}\n' "$ROOT/tools/js/tsconfig.json" "$list" > "$out"
}
measure basedpyright 900 $TYPES/bin/basedpyright --pythonpath "$BENCH_DIR/env/bin/python" --outputjson "${fork_py[@]}"
# --verifytypes reads neither --pythonpath nor the project's config: it finds the package through whichever python3
# is first on PATH, with no project root to search. So the bench's env/bin goes first on PATH, where the app is
# installed editable (nhw run 1227: the system python3 has no new_home_warranty, so both roots were empty and it
# reported "No py.typed file found").
measure verifytypes 900 env PATH="$BENCH_DIR/env/bin:$PATH" $TYPES/bin/basedpyright \
	--verifytypes "$APP" --ignoreexternal --outputjson
if [ -n "$UPSTREAM_BASE" ]; then
	measure vulture 300 $TYPES/bin/vulture --min-confidence "$VULTURE_MIN_CONFIDENCE" "${fork_py[@]}"
else
	# Not through xargs, which turns vulture's own status (3: findings) into 123.
	measure vulture 300 bash -c "git -c safe.directory='*' ls-files -z -- '*.py' |
	{ mapfile -d '' files; $TYPES/bin/vulture --min-confidence $VULTURE_MIN_CONFIDENCE \"\${files[@]}\"; }"
fi
# Vendored third-party code (public/js/vendor/ and the like, unmodified copies) is never the app's: tsconfig.json,
# biome.json, ratchet.py's scans and fork lists, and the lists below all leave out **/vendor/**.
JS_FILES=('*.js' ':(exclude,glob)**/vendor/**')
js_present="$(tracked "${JS_FILES[@]}" | tr -d '\0')"
[ -z "$UPSTREAM_BASE" ] || js_present="${fork_js[*]}"
# JavaScript: Frappe's desk loads form and report scripts as plain .js, so they stay .js and are checked as strict
# TypeScript through JSDoc. The tools come from tools/js/package.json (exact pins) and its pnpm lock, into /tmp/js:
# the checkout is read-only. An app with no desk script measures nothing there and scores its best.
if [ -n "$js_present" ]; then
	node_dir="$(su frappe -s /bin/bash -lc 'dirname "$(command -v node)"')"
	export PATH="$node_dir:$PATH"
	mkdir -p /tmp/js
	# The image's JS tools count only when built from this exact package.json and lock (pnpm's frozen install).
	JS=/tmp/js
	if [ -x /opt/ci/js/node_modules/.bin/tsc ] && [ -f "$ROOT/tools/js/pnpm-lock.yaml" ] &&
		cmp -s /opt/ci/js/package.json "$ROOT/tools/js/package.json" &&
		cmp -s /opt/ci/js/pnpm-lock.yaml "$ROOT/tools/js/pnpm-lock.yaml"; then
		JS=/opt/ci/js
		echo "js tools: the image's (same package.json and lock)"
	elif [ "$(/opt/ci/pnpm/bin/pnpm --version 2>/dev/null)" = "$PNPM_VERSION" ]; then
		echo "pnpm $PNPM_VERSION: the image's"
		mkdir -p /tmp/pnpm/bin && ln -sf /opt/ci/pnpm/bin/pnpm /tmp/pnpm/bin/pnpm
	else
		limit 300 "pnpm" npm install --global --prefix /tmp/pnpm --no-audit --no-fund --silent "pnpm@$PNPM_VERSION"
	fi
	if [ "$JS" = /opt/ci/js ]; then
		:
	elif cp "$ROOT/tools/js/package.json" /tmp/js/ && [ -f "$ROOT/tools/js/pnpm-lock.yaml" ]; then
		cp "$ROOT/tools/js/pnpm-lock.yaml" /tmp/js/
		limit 600 "js tools" /tmp/pnpm/bin/pnpm install --dir /tmp/js --frozen-lockfile --ignore-scripts --silent
	else
		# No lock yet: resolve one, and print it for the owner to commit (the run fails at its end, RATCHET_NO_LOCK).
		limit 600 "js tools" /tmp/pnpm/bin/pnpm install --dir /tmp/js --ignore-scripts --silent
		no_lock=1
	fi
	if [ -n "$UPSTREAM_BASE" ]; then
		fork_tsconfig /tmp/js/tsconfig.fork.json "${fork_js[@]}"
		measure tsc 300 $JS/node_modules/.bin/tsc -p /tmp/js/tsconfig.fork.json --pretty false
		if [ "${#fork_js_added[@]}" -gt 0 ]; then
			fork_tsconfig /tmp/js/tsconfig.added.json "${fork_js_added[@]}"
			measure type-coverage 300 $JS/node_modules/.bin/type-coverage -p /tmp/js/tsconfig.added.json --strict --detail --json-output
		else
			echo '{"correctCount": 0, "totalCount": 0}' > "$QUALITY/type-coverage.out"; echo 0 > "$QUALITY/type-coverage.rc"
		fi
		measure biome 300 $JS/node_modules/.bin/biome lint --reporter=github --error-on-warnings "${fork_js[@]}"
	else
		measure tsc 300 $JS/node_modules/.bin/tsc -p "$ROOT/tools/js/tsconfig.json" --pretty false
		measure type-coverage 300 $JS/node_modules/.bin/type-coverage -p "$ROOT/tools/js/tsconfig.json" --strict --detail --json-output
		measure biome 300 bash -c "git -c safe.directory='*' ls-files -z -- '*.js' ':(exclude,glob)**/vendor/**' |
	{ mapfile -d '' files; $JS/node_modules/.bin/biome lint --reporter=github --error-on-warnings \"\${files[@]}\"; }"
	fi
else
	for name in tsc biome; do : > "$QUALITY/$name.out"; echo 0 > "$QUALITY/$name.rc"; done
	echo '{"correctCount": 0, "totalCount": 0}' > "$QUALITY/type-coverage.out"; echo 0 > "$QUALITY/type-coverage.rc"
fi
cd /
# Any diagnostics, in full, for whoever lowers the counts; then the verdicts. A regression ends the gate here, in
# the fast tier, before the site is built (Code Quality and Testing: slow tests run only after the fast tier passes).
# No cap: an owner fixes findings only from this log (checkers never run on a desktop), and a capped printout hid
# every regression past it (vin-storyteller run 951: none of its +32 Python findings shown). basedpyright's errors,
# tsc's, Biome's and vulture's are printed as one list in the form `file:line: rule message`, sorted by file, then by
# line as a number. Each message is its first line; a checker's output that does not parse is printed whole after it,
# and so is verifytypes' whenever it did not read the package.
"$BENCH_DIR/env/bin/python" - "$ROOT" "$QUALITY" <<'FINDINGS' || true
import json, re, sys
from pathlib import Path

root, quality = sys.argv[1].rstrip("/") + "/", Path(sys.argv[2])
findings, unparsed = [], []

def read(name):
	path = quality / name
	return path.read_text(errors="replace") if path.is_file() else ""

def add(path, line, rule, message):
	path = path[len(root):] if path.startswith(root) else path
	findings.append((path, int(line), f"{path}:{line}: {rule} {message.splitlines()[0] if message else ''}".rstrip()))

try:
	for d in json.loads(read("basedpyright.out") or "{}").get("generalDiagnostics", []):
		if d.get("severity") == "error":
			add(d["file"], d["range"]["start"]["line"] + 1, d.get("rule", ""), d.get("message", ""))
except (ValueError, KeyError, TypeError):
	unparsed.append(("basedpyright", read("basedpyright.out")))
for name, pattern in (
	("tsc", r"^(?P<path>.+?)\((?P<line>\d+),\d+\): error (?P<rule>TS\d+): (?P<message>.*)$"),
	("biome", r"^::\w+ title=(?P<rule>[^,]*),file=(?P<path>[^,]+),line=(?P<line>\d+)[^:]*::(?P<message>.*)$"),
	("vulture", r"^(?P<path>.+?):(?P<line>\d+): (?P<message>.*?)(?P<rule>)$"),
):
	for text in read(f"{name}.out").splitlines():
		match = re.match(pattern, text)
		if match:
			add(match["path"], match["line"], match["rule"] or name, match["message"])
		elif text.strip() and not text.startswith(" "):
			unparsed.append((name, text))
for _, _, text in sorted(findings, key=lambda finding: finding[:2]):
	print(text)
for name, text in unparsed:
	print(f"{name}: {text.replace(root, '')}")
# verifytypes: its public symbol counts when it read the package. When it did not (no symbols, output that is not
# its JSON report, or an exit other than 0 or 1), its whole output and stderr, since the cause is in them and the
# gate log otherwise shows only "verifytypes: exit 1, 41 lines" (compliance run 1066, meta run 1064).
status, out, err = read("verifytypes.rc").strip(), read("verifytypes.out"), read("verifytypes.err")
try:
	counts = json.loads(out)["typeCompleteness"]["exportedSymbolCounts"]
	kinds = [int(counts[kind]) for kind in ("withKnownType", "withAmbiguousType", "withUnknownType")]
except (ValueError, KeyError, TypeError):
	kinds = []
if status in {"0", "1"} and sum(kinds) > 0:
	print(f"verifytypes: {sum(kinds)} public symbols: {kinds[0]} known, {kinds[1]} ambiguous, {kinds[2]} unknown type")
	print(f"verifytypes: read {json.loads(out)['typeCompleteness'].get('moduleRootDirectory', '')}")
elif status:
	print(f"verifytypes: exit {status}, did not read the package; its output and stderr, whole:")
	for text in (out + err).splitlines():
		print(f"verifytypes: {text.replace(root, '')}")
FINDINGS
# type-coverage --detail's report, whole: its untyped identifiers with file, line and name (the field layout varies by
# version, so it is printed as it is rather than parsed; webshop run 23).
{ cat "$QUALITY/type-coverage.out" 2>/dev/null | sed "s#$ROOT/##g"; } || true
fast_status=0
# A regressed metric's own findings follow its RATCHET_REGRESSION line, paths relative to the checkout, so the log's
# last lines name what regressed (inventory run 1364: js_lint 30 -> 31 with no Biome line in view).
$RATCHET check fast "$QUALITY" "$BASELINE" "$QUALITY/verdicts.jsonl" "$ROOT" || fast_status=$?
case $fast_status in
	0) ;;
	3) echo "RATCHET_REGRESSION: the fast tier regressed"; exit 2 ;;
	*) echo "RATCHET_TOOL_FAILED: a checker did not run to completion"; exit 2 ;;
esac

step install
install_apps="--install-app erpnext --install-app payments"
for dep_name in "${dep_names[@]}"; do
	install_apps+=" --install-app $dep_name"
done
# A failed install would otherwise end the gate with exit 1 and nothing printed: new-site's output goes to its log
# (compliance f5f6335, construction 24d60bd). On any failure here the gate prints INSTALL_FAILED with the command,
# the last 60 lines of new-site's log, and the tail of each bench, site and database log, then exits 1.
install_failed() {
	local status=$?
	echo "INSTALL_FAILED $1 (exit $status) $(date -u +%T)"
	tail -60 "$BENCH_DIR/new-site.log" 2>/dev/null | sed 's/^/new-site: /' || true
	local log
	for log in "$BENCH_DIR"/logs/*.log "$BENCH_DIR/sites/$SITE"/logs/*.log /var/log/mysql/error.log; do
		[ -s "$log" ] || continue
		echo "--- ${log#"$BENCH_DIR"/} (last 40 lines)"
		tail -40 "$log" || true
	done
	exit 1
}
frappe_limit 2400 "new-site" "bench new-site $SITE --db-root-password $DB_ROOT_PASSWORD --admin-password ci-admin --mariadb-user-host-login-scope=localhost $install_apps --install-app $APP >new-site.log 2>&1" ||
	install_failed new-site
as_frappe "bench --site $SITE set-config allow_tests true" || install_failed "set-config allow_tests"
setup_hook site || install_failed "setup site"

step migrate
# Twice: the second run proves the fixtures and patches converge instead of piling up.
# The app's state is what it owns on the site: its DocTypes, Custom Fields and Property Setters, counted by its module.
# The second migrate must leave all three as the first left them. An app may own none of one kind (a fields-only app
# has no DocTypes, a helper app has neither), so no single count must be above 0; what proves the app installed is
# its Module Def.
app_state() {
	local dt
	for dt in DocType 'Custom Field' 'Property Setter'; do
		printf '%s ' "$(site_count "{'dt': '$dt', 'filters': {'module': '$MODULE'}}")"
	done
}
frappe_limit 1800 "migrate 1" "bench --site $SITE migrate >/dev/null"
state_before="$(app_state)"
frappe_limit 1800 "migrate 2" "bench --site $SITE migrate >/dev/null"
state_after="$(app_state)"
modules="$(site_count "{'dt': 'Module Def', 'filters': {'app_name': '$APP'}}")"
echo "$APP state (doctypes fields property-setters): $state_before after one migrate, $state_after after two; module defs: $modules"
case "$state_before $state_after $modules" in *COUNT_FAILED*) echo "MIGRATE_NOT_IDEMPOTENT"; exit 5 ;; esac
[ "$state_before" = "$state_after" ] && [ "$modules" -gt 0 ] || { echo "MIGRATE_NOT_IDEMPOTENT"; exit 5; }
# The state above counts fields by module, and uninstall removes only fields tagged with the app's module, so a
# prefixed field without it is invisible to both checks and outlives the uninstall unless the app deletes it itself
# (documenso's install.py made 16 such fields; dc-ci-3 read `0` fields twice). Every prefixed field carries the module.
if [ -n "$PREFIX" ]; then
	all_prefixed="$(prefixed_fields "$PREFIX")"
	module_prefixed="$(prefixed_fields "$PREFIX" "$MODULE")"
	echo "$PREFIX fields: $all_prefixed, $module_prefixed of them in module $MODULE"
	[ "$all_prefixed" = "$module_prefixed" ] || { echo "FIELDS_WITHOUT_MODULE"; exit 5; }
fi

step tests
# Frappe's --coverage starts coverage.py with the app as its source; the rc file in sites/ (the command's working
# directory) turns on branch measurement and sets the report's rules.
cat > "$BENCH_DIR/sites/.coveragerc" <<'RC'
[run]
branch = True
# Frappe's --coverage passes its STANDARD_EXCLUSIONS as omit, overriding this file for the site run; a pure run
# would otherwise measure the same files at 0%. Both runs measure the same set; patches are held to a test below.
omit =
	*/patches/*
	*/doctype/*/*_dashboard.py

[report]
omit =
	*/tests/*
	*/test_*.py
	*/tools/*
show_missing = True
# Imports only a type checker reads are never executed, and the package's __version__ line runs when frappe
# imports the app at start-up, before coverage starts.
exclude_also =
	if TYPE_CHECKING:
	^__version__ =
skip_covered = True
fail_under = 100
RC
chown "$(id -u frappe):$(id -g frappe)" "$BENCH_DIR/sites/.coveragerc"
as_frappe "bench --site $SITE set-config host_name http://$SITE:$SITE_PORT"
echo "   $(date -u +%T) $STEP:bench serve"
su frappe -s /bin/bash -c "cd $BENCH_DIR && exec bench serve --port $SITE_PORT --noreload" >/tmp/site-serve.log 2>&1 &
site_serve=$!
for _ in $(seq "$SITE_START_SECONDS"); do
	(exec 3<>"/dev/tcp/127.0.0.1/$SITE_PORT") 2>/dev/null && break
	sleep 1
done
(exec 3<>"/dev/tcp/127.0.0.1/$SITE_PORT") 2>/dev/null ||
	{ echo "SITE_SERVE_DOWN: bench serve never listened on $SITE_PORT"; cat /tmp/site-serve.log; exit 2; }
echo "site $SITE served at http://$SITE:$SITE_PORT"
set +e
frappe_limit 3600 "run-tests" "bench --site $SITE run-tests --app $APP --coverage --junit-xml-output $JUNIT" 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}
set -e
grep -q '^STEP_TIMEOUT ' "$LOG" && exit 10
# KNOWN_UPSTREAM_FAILURES: when the site run failed, its JUnit report's failing tests are read; if there are some and
# every one is listed, each is printed with its evidence and the run counts as passed. Anything else stands.
if [ "$rc" != 0 ] && [ "${#KNOWN_UPSTREAM_FAILURES[@]}" -gt 0 ] && [ -s "$JUNIT" ]; then
	mapfile -t failed < <($RATCHET failures "$JUNIT")
	unlisted=0
	for test in "${failed[@]}"; do
		evidence=""
		for known in "${KNOWN_UPSTREAM_FAILURES[@]}"; do
			# A failing subTest is reported as "<test> (key='value')"; it matches its test's entry (insights run 10).
			[ "${known%% *}" = "${test%% (*}" ] && evidence="${known#* }"
		done
		if [ -n "$evidence" ]; then
			echo "KNOWN_UPSTREAM_FAILURE $test ($evidence)"
		else
			echo "UNLISTED_FAILURE $test"
			unlisted=1
		fi
	done
	[ "${#failed[@]}" -gt 0 ] && [ "$unlisted" = 0 ] && rc=0
fi
# A run that discovered nothing exits 0 too: it only counts if tests ran, and every test defined in the tree ran.
grep -Eq "^Ran [1-9][0-9]* " "$LOG" || { echo "NO_TESTS_RAN"; rc=3; }
test_dirs=("$APP")
if [ -n "$PURE_TESTS" ]; then
	test_dirs+=("$PURE_TESTS")
	# Run from sites/, where frappe wrote .coverage and the rc file lives, so the combine below finds both.
	set +e
	frappe_limit 300 "pure tests" "cd sites && ../env/bin/python -m coverage run --rcfile=.coveragerc --data-file=.coverage.pure \
		--source=$BENCH_DIR/apps/$APP -m pytest -p no:cacheprovider -q --junitxml=$PURE_JUNIT $BENCH_DIR/apps/$APP/$PURE_TESTS" \
		2>&1 | tee -a "$LOG"
	pure_rc=${PIPESTATUS[0]}
	set -e
	grep -q '^STEP_TIMEOUT ' "$LOG" && exit 10
	# A failing pure suite never overwrites a site failure's code.
	[ "$pure_rc" = 0 ] || { echo "PURE_TESTS_FAILED rc=$pure_rc"; [ "$rc" = 0 ] && rc=2; }
	# Tests ran when pytest's last summary line counts any passed, failed or errored, in whatever order it lists them
	# ("2 failed, 9 passed in 1.2s"; a "^N passed" match missed that and turned social_publishing run 1234's
	# PURE_TESTS_FAILED into rc 3). Like the pure failure, it never overwrites an earlier failure's code.
	pure_ran="$(grep -E '^(=+ )?[0-9]+ [a-z]+.* in [0-9.]+s( \([0-9:]+\))?( =+)?$' "$LOG" | tail -1 |
		grep -Eo '[0-9]+ (passed|failed|errors?)\b' | awk '{ n += $1 } END { print n + 0 }' || true)"
	[ "${pure_ran:-0}" -gt 0 ] || { echo "NO_PURE_TESTS_RAN"; [ "$rc" = 0 ] && rc=3; }
fi
# su's child is the server (bench execs into frappe's serve), so it is stopped by parent, as the desk's is below.
pkill -P "$site_serve" || true
wait "$site_serve" || true
# Each defined test is keyed by its file's module and its name, so two files with a test of the same name count as two
# (a name-only sort -u merged them: inventory 166 names for 168 tests, referrals 139 for 140). A JUnit testcase
# matches when its classname has the module as a dotted segment (unittest's <module>.<Class>, pytest's dotted path)
# and its name is the test's; pytest names a parametrized case test_x[…], and unittest a failing subTest
# "test_x (key='value')" with no plain test_x entry (insights run 9).
mapfile -t DEFINED_TESTS < <(cd "$ROOT" && tracked "${test_dirs[@]}" | grep -z '/test_[^/]*\.py$' |
	xargs -0 grep -HoP '^\s*def \Ktest_\w+' | sed -E 's#^(.*/)?([^/]+)\.py:#\2 #' | sort -u)
for entry in "${DEFINED_TESTS[@]}"; do
	read -r module test <<<"$entry"
	grep -Eqs "classname=\"([^\"]*\.)?$module(\.[^\"]*)?\" name=\"$test(\"|\[| \()" "$JUNIT" "$PURE_JUNIT" ||
		{ echo "TEST_NOT_RUN $module.$test"; rc=4; }
done
# Coverage never measures patches (frappe omits them), so every tracked patch module must be imported by name in a
# tracked test file: <app>.patches.<…>.<module>.
mapfile -t PATCHES < <(cd "$ROOT" && tracked "$APP" | grep -z '/patches/.*\.py$' | grep -zv '/__init__\.py$' |
	tr '\0' '\n' | sed 's/\.py$//; s#/#.#g')
# UPSTREAM_BASE: only the patches the fork added are its own to test (upstream's are upstream's).
if [ -n "$UPSTREAM_BASE" ]; then
	mapfile -t PATCHES < <($RATCHET files "$QUALITY/fork-lines.json" .py added | grep '/patches/' |
		grep -v '/__init__\.py$' | sed 's/\.py$//; s#/#.#g')
fi
for patch in "${PATCHES[@]}"; do
	(cd "$ROOT" && tracked "${test_dirs[@]}" | grep -z '/test_[^/]*\.py$' | xargs -0r grep -qF "$patch") ||
		{ echo "PATCH_UNTESTED $patch"; [ "$rc" = 0 ] && rc=4; }
done
cp "$JUNIT" "$QUALITY/junit-site.xml" 2>/dev/null || true
[ -z "$PURE_TESTS" ] || cp "$PURE_JUNIT" "$QUALITY/junit-pure.xml" 2>/dev/null || true
$RATCHET check slow "$QUALITY" "$BASELINE" "$QUALITY/verdicts.jsonl" "$ROOT" || { echo "RATCHET_REGRESSION: the slow tier regressed"; [ "$rc" = 0 ] && rc=8; }
step coverage
coverage_cmd="../env/bin/python -m coverage report --rcfile=.coveragerc"
if [ -n "$PURE_TESTS" ]; then
	coverage_cmd="../env/bin/python -m coverage combine --append --rcfile=.coveragerc --data-file=.coverage .coverage.pure && $coverage_cmd"
fi
if [ -z "$UPSTREAM_BASE" ]; then
	if ! as_frappe "cd sites && $coverage_cmd"; then
		echo "COVERAGE_BELOW_100"
		[ "$rc" = 0 ] && rc=6
	fi
else
	# UPSTREAM_BASE: the report is printed for the log, and the floor holds for the fork's own lines: no measured line
	# of a file the fork added, and no changed line of an upstream file, may be missed, nor a branch leaving one.
	as_frappe "cd sites && $coverage_cmd --fail-under=0 && ../env/bin/python -m coverage json --rcfile=.coveragerc \
		--fail-under=0 -q -o $BENCH_DIR/sites/coverage-fork.json" || { echo "COVERAGE_REPORT_FAILED"; exit 2; }
	if ! $RATCHET forkcoverage "$BENCH_DIR/sites/coverage-fork.json" "$BENCH_DIR/sites" "$BENCH_DIR/apps/$APP" \
		"$QUALITY/fork-lines.json"; then
		echo "COVERAGE_BELOW_100 on fork lines"
		[ "$rc" = 0 ] && rc=6
	fi
fi

# The desk for a browser check, only when runner-ci.sh asks with DESK_PORT and the suite passed: the app's seed
# (tools/desk-check/seed.py), the site served on that port, DESK_READY, then a bounded wait for the runner's browser
# to finish (/tmp/desk-done). The browser runs on the runner inside the job's scope; its result is runner-ci.sh's
# to report. bench serve is stopped before the uninstall, so nothing holds the site. (From Last Video Store's
# market_pricing f366c8e.)
if [ -n "$DESK_PORT" ] && [ "$rc" = 0 ]; then
	step desk
	if [ -f "$ROOT/tools/desk-check/seed.py" ] && install -m 644 "$ROOT/tools/desk-check/seed.py" /tmp/desk-seed.py &&
		frappe_limit 300 "desk seed" "cd sites && ../env/bin/python /tmp/desk-seed.py $SITE" &&
		frappe_limit 60 "bench use" "bench use $SITE"; then
		echo "   $(date -u +%T) $STEP:bench serve"
		su frappe -s /bin/bash -c "cd $BENCH_DIR && exec bench serve --port $DESK_PORT --noreload" >/tmp/desk-serve.log 2>&1 &
		serve=$!
		for _ in $(seq "$DESK_START_SECONDS"); do
			(exec 3<>"/dev/tcp/127.0.0.1/$DESK_PORT") 2>/dev/null && break
			sleep 1
		done
		if (exec 3<>"/dev/tcp/127.0.0.1/$DESK_PORT") 2>/dev/null; then
			echo "DESK_READY"
			for _ in $(seq "$DESK_WAIT_SECONDS"); do
				[ -e /tmp/desk-done ] && break
				sleep 1
			done
			[ -e /tmp/desk-done ] || echo "DESK_FAILED: the browser check never reported back"
		else
			echo "DESK_FAILED: bench serve never listened on $DESK_PORT"
		fi
		# The server is su's child: bench replaces itself with `python -m frappe.utils.bench_helper frappe serve`, so
		# its command line no longer says "bench serve" and a match by name finds nothing (mp-ci-3 waited forever).
		pkill -P "$serve" || true
		wait "$serve" || true
	else
		echo "DESK_FAILED: tools/desk-check/seed.py is missing or did not run"
	fi
fi

step uninstall
if [ "$rc" = 0 ]; then
	frappe_limit 600 "uninstall-app" "bench --site $SITE uninstall-app $APP --yes --no-backup >/dev/null"
	if [ -n "$PREFIX" ]; then
		left_fields="$(prefixed_fields "$PREFIX")"
		left_singles="$(prefixed_singles "$PREFIX")"
	else
		left_fields=0
		left_singles=0
	fi
	left_module_fields="$(site_count "{'dt': 'Custom Field', 'filters': {'module': '$MODULE'}}")"
	left_doctypes="$(site_count "{'dt': 'DocType', 'filters': {'module': '$MODULE'}}")"
	echo "after uninstall: $left_fields ${PREFIX:-(no prefix)} fields, $left_singles stored settings values, $left_module_fields module fields, $left_doctypes doctypes"
	[ "$left_fields" = 0 ] && [ "$left_singles" = 0 ] && [ "$left_module_fields" = 0 ] && [ "$left_doctypes" = 0 ] ||
		{ echo "UNINSTALL_LEFT_BEHIND"; rc=7; }
fi

# Last: a baseline that improved, or was never seeded, fails the run (the checkout is read-only, so the owner commits
# the printed baseline). Run after everything else so one run gives the whole baseline.
# A run that already failed has partial counts (an errored test moves test_count), so its end judges nothing and
# prints no baseline (lending f50af18 run 947 printed RATCHET_STALE test_count after 7 test errors).
final_args=()
[ "$rc" = 0 ] || final_args=(failed)
$RATCHET final "$QUALITY/verdicts.jsonl" "$BASELINE" "${final_args[@]}" || [ "$rc" != 0 ] || rc=9
if [ "${no_lock:-0}" = 1 ]; then
	echo "RATCHET_NO_LOCK: commit this as tools/js/pnpm-lock.yaml"
	echo "RATCHET_LOCK_BEGIN"; cat /tmp/js/pnpm-lock.yaml; echo "RATCHET_LOCK_END"
	[ "$rc" != 0 ] || rc=9
fi
echo "== RESULT rc=$rc tests_defined=${#DEFINED_TESTS[@]} $(date -u +%T)"
exit "$rc"
}
