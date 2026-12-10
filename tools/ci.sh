#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# The whole gate in ONE throwaway container: the Forgejo workflow runs it on every push and pull request
# (.forgejo/workflows/ci.yml), and tools/runner-ci.sh runs the same script in a podman container on a build runner
# while iterating. Runs as root inside the official ERPNext image the workflow pins. Steps, each stopping the gate:
#   1. lint: ruff format --check and ruff check (pyproject.toml's settings);
#   2. services: MariaDB and Redis inside the container (the runners have no service containers);
#   3. apps: frappe and erpnext at prod's commits, payments at prod's commit, the app's required apps (DEPS) at their
#      pinned commits, this checkout;
#   4. install: a fresh site with erpnext, payments, the DEPS and this app;
#   5. migrate: twice, and the second run must change nothing the app owns (fixtures converge);
#   6. tests: every unit and integration test, with branch coverage of the app's code. The gate fails unless tests
#      ran, every `def test_…` in the tree is in the JUnit report, and coverage is 100% (a line may be excluded
#      only with `# pragma: no cover` and the reason beside it). Patches and doctype dashboards are outside
#      coverage, as frappe's own run omits them; each patch module must be imported by its dotted name in a test;
#   7. uninstall: the app comes off the site and leaves none of its doctypes or prefixed fields behind.
# Every slow command runs under a time limit and prints its own timestamped line first, so a stalled run ends in
# minutes with `STEP_TIMEOUT <step>:<command>` (rc 10) and the log names where it stopped.
# Copied from frappe-payment-moneris's tools/ci.sh (b29b9b5) and extended for the App Map's rule 20.
#
# A copy sets only the knobs below (APP, MODULE, PREFIX, SITE, DEPS, RUNTIME_PIP, TEST_PIP, PURE_TESTS, SETUP_HOOK,
# FIXTURE_GEN) and changes nothing else.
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
# --------------------------------------------------------------------------------------------------------------------
BENCH_DIR=/home/frappe/frappe-bench
DB_ROOT_PASSWORD=ci-root
JUNIT="$BENCH_DIR/sites/$APP-junit.xml"
PURE_JUNIT="$BENCH_DIR/sites/$APP-pure-junit.xml"
PYTEST_VERSION=9.2.0
LOG="$BENCH_DIR/$APP-tests.log"
RUFF_VERSION=0.17.4
# The gate reads the commit's tracked files only, straight from the checkout: on a runner that is the app's main
# checkout, mounted read-only (Git and Commits → No snapshots), so nothing here writes into it.
tracked() { git -c safe.directory='*' -C "$ROOT" ls-files -z -- "$@"; }
COVERAGE_SPEC="coverage>=7.10,<8"  # 7.10 is the first release that measures Python 3.14
DB_WAIT_SECONDS=60
# The Forgejo job has its own network; a build runner shares the host's, so runner-ci.sh moves these into the
# runner job's granted port block.
DB_PORT="${DB_PORT:-3306}"
REDIS_PORT="${REDIS_PORT:-6379}"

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

# One app at one commit into apps/<name>, fetched at depth 1 by its commit id, as the bench's own user.
fetch_app() {
	local name="$1" url="$2" ref="$3"
	frappe_limit 300 "fetch $name" "rm -rf apps/$name && git init --quiet apps/$name &&
		git -C apps/$name fetch --quiet --depth 1 $url $ref &&
		git -C apps/$name checkout --quiet FETCH_HEAD"
}

# The image's copy of an app, if it isn't the release prod runs, is replaced wholesale (never copied over: files
# only the newer release has would stay behind and be imported).
pin_app() {
	local name="$1" ref="$2" version="$3" have
	have="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$BENCH_DIR/apps/$name/$name/__init__.py")"
	if [ "$have" = "$version" ]; then
		echo "$name $have (the image's, prod's release)"
		return
	fi
	echo "$name $have in the image; replacing with $version ($ref)"
	fetch_app "$name" "https://github.com/frappe/$name" "$ref"
}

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

step lint
limit 300 "ruff venv" bash -c "python3 -m venv /tmp/lint && /tmp/lint/bin/pip install --quiet 'ruff==$RUFF_VERSION'"
(cd "$ROOT" && tracked '*.py' | xargs -0 /tmp/lint/bin/ruff format --check --no-cache &&
	tracked '*.py' | xargs -0 /tmp/lint/bin/ruff check --no-cache)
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
echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4
limit 300 "apt-get update" apt-get update -qq
# The redirect sits inside the command, so limit's own lines (the timestamp, STEP_TIMEOUT) still reach the log.
limit 600 "apt-get install" bash -c \
	"DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends mariadb-server redis-server >/dev/null"
mkdir -p /run/mysqld && chown mysql:mysql /run/mysqld
cat > /etc/mysql/conf.d/frappe.cnf <<CNF
[mysqld]
port = $DB_PORT
bind-address = 127.0.0.1
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci
skip-character-set-client-handshake
CNF
mysqld_safe >/dev/null 2>&1 &
# Redis writes its snapshot in its working directory, so it starts in a writable one (Bench Gotchas).
(cd /tmp && redis-server --port "$REDIS_PORT" --bind 127.0.0.1 --save "" --daemonize yes >/dev/null)
# mariadb-admin retries the connection itself until the server answers.
mariadb-admin --wait="$DB_WAIT_SECONDS" --connect-timeout=2 --silent ping
mariadb -e "ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD('$DB_ROOT_PASSWORD') OR unix_socket; FLUSH PRIVILEGES;"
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
fetch_app payments https://github.com/frappe/payments "$PAYMENTS_REF"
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
frappe_limit 900 "pip frappe erpnext payments" "env/bin/pip install --quiet -e apps/frappe -e apps/erpnext -e apps/payments"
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
frappe_limit 300 "pip test tools" "env/bin/pip install --quiet unittest-xml-reporting==3.2.0 '$COVERAGE_SPEC'$test_pip"
# pip runs quietly, so one line records what the test tools resolved to.
echo "TEST_TOOLS: $(as_frappe "env/bin/pip freeze --all" | grep -iE "^($test_tools)==" | paste -sd' ' -)"
printf '%s\n' frappe erpnext payments "${dep_names[@]}" "$APP" > "$BENCH_DIR/sites/apps.txt"
as_frappe "bench set-config -g db_host 127.0.0.1 && bench set-config -gp db_port $DB_PORT"
for key in redis_cache redis_queue redis_socketio; do
	as_frappe "bench set-config -g $key redis://127.0.0.1:$REDIS_PORT"
done
# The image keeps its built assets beside sites/ (a volume); email rendering reads sites/assets/assets.json.
as_frappe "ln -sfn $BENCH_DIR/assets sites/assets"

step install
install_apps="--install-app erpnext --install-app payments"
for dep_name in "${dep_names[@]}"; do
	install_apps+=" --install-app $dep_name"
done
frappe_limit 1200 "new-site" "bench new-site $SITE --db-root-password $DB_ROOT_PASSWORD --admin-password ci-admin --mariadb-user-host-login-scope=localhost $install_apps --install-app $APP >/dev/null"
as_frappe "bench --site $SITE set-config allow_tests true"
setup_hook site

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
frappe_limit 900 "migrate 1" "bench --site $SITE migrate >/dev/null"
state_before="$(app_state)"
frappe_limit 900 "migrate 2" "bench --site $SITE migrate >/dev/null"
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
set +e
frappe_limit 1800 "run-tests" "bench --site $SITE run-tests --app $APP --coverage --junit-xml-output $JUNIT" 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}
set -e
grep -q '^STEP_TIMEOUT ' "$LOG" && exit 10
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
	grep -Eq "^[1-9][0-9]* passed" "$LOG" || { echo "NO_PURE_TESTS_RAN"; rc=3; }
fi
mapfile -t DEFINED_TESTS < <(cd "$ROOT" && tracked "${test_dirs[@]}" | grep -z '/test_[^/]*\.py$' |
	xargs -0 grep -hoP '^\s*def \Ktest_\w+' | sort -u)
for test in "${DEFINED_TESTS[@]}"; do
	# pytest names a parametrized case test_x[…].
	grep -Eqs "name=\"$test(\"|\[)" "$JUNIT" "$PURE_JUNIT" || { echo "TEST_NOT_RUN $test"; rc=4; }
done
# Coverage never measures patches (frappe omits them), so every tracked patch module must be imported by name in a
# tracked test file: <app>.patches.<…>.<module>.
mapfile -t PATCHES < <(cd "$ROOT" && tracked "$APP" | grep -z '/patches/.*\.py$' | grep -zv '/__init__\.py$' |
	tr '\0' '\n' | sed 's/\.py$//; s#/#.#g')
for patch in "${PATCHES[@]}"; do
	(cd "$ROOT" && tracked "${test_dirs[@]}" | grep -z '/test_[^/]*\.py$' | xargs -0r grep -qF "$patch") ||
		{ echo "PATCH_UNTESTED $patch"; [ "$rc" = 0 ] && rc=4; }
done
step coverage
coverage_cmd="../env/bin/python -m coverage report --rcfile=.coveragerc"
if [ -n "$PURE_TESTS" ]; then
	coverage_cmd="../env/bin/python -m coverage combine --append --rcfile=.coveragerc --data-file=.coverage .coverage.pure && $coverage_cmd"
fi
if ! as_frappe "cd sites && $coverage_cmd"; then
	echo "COVERAGE_BELOW_100"
	[ "$rc" = 0 ] && rc=6
fi

step uninstall
if [ "$rc" = 0 ]; then
	frappe_limit 600 "uninstall-app" "bench --site $SITE uninstall-app $APP --yes --no-backup >/dev/null"
	if [ -n "$PREFIX" ]; then
		left_fields="$(prefixed_fields "$PREFIX")"
	else
		left_fields=0
	fi
	left_module_fields="$(site_count "{'dt': 'Custom Field', 'filters': {'module': '$MODULE'}}")"
	left_doctypes="$(site_count "{'dt': 'DocType', 'filters': {'module': '$MODULE'}}")"
	echo "after uninstall: $left_fields ${PREFIX:-(no prefix)} fields, $left_module_fields module fields, $left_doctypes doctypes"
	[ "$left_fields" = 0 ] && [ "$left_module_fields" = 0 ] && [ "$left_doctypes" = 0 ] ||
		{ echo "UNINSTALL_LEFT_BEHIND"; rc=7; }
fi

echo "== RESULT rc=$rc tests_defined=${#DEFINED_TESTS[@]} $(date -u +%T)"
exit "$rc"
}
