#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# The whole gate in ONE throwaway container: the Forgejo workflow runs it on every push and pull request
# (.forgejo/workflows/ci.yml), and tools/runner-ci.sh runs the same script in a podman container on a build runner
# while iterating. Runs as root inside the official ERPNext image the workflow pins. Steps, each stopping the gate:
#   1. lint: ruff format --check and ruff check (pyproject.toml's settings), every recorded Helcim request and
#      response validated against Helcim's API definitions pinned in tools/helcim_api (tools.validate_fixtures),
#      and the recordings in step with tools/gen_fixtures.py;
#   2. services: MariaDB and Redis inside the container (the runners have no service containers);
#   3. apps: frappe and erpnext at prod's commits, payments at prod's commit, this checkout;
#   4. install: a fresh site with erpnext, payments and this app;
#   5. migrate: twice, and the second run must change nothing (the app's doctypes stay as they are);
#   6. tests: every unit and integration test, with branch coverage of the app's code. The gate fails unless tests
#      ran, every `def test_…` in the tree is in the JUnit report, and coverage is 100% (a line may be excluded
#      only with `# pragma: no cover` and the reason beside it);
#   7. uninstall: the app comes off the site and leaves none of its doctypes, no Custom Field tagged with its
#      module and none named with its helcim_ prefix (it adds no custom fields today).
# Nothing calls Helcim: helcim_client.transport is the only HTTP seam and the tests replace it. Shape from
# frappe-payment-square's tools/ci.sh (after frappe-new-home-warranty 9a868d3), for the Frappe App Testing Standard.
#
# usage (in the job container, from the checkout): bash tools/ci.sh
{
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP=payment_helcim
MODULE="Payment Helcim"
BENCH_DIR=/home/frappe/frappe-bench
SITE=helcim.test
DB_ROOT_PASSWORD=ci-root
JUNIT="$BENCH_DIR/sites/$APP-junit.xml"
LOG="$BENCH_DIR/$APP-tests.log"
RUFF_VERSION=0.17.4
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

as_frappe() { su frappe -s /bin/bash -c "cd $BENCH_DIR && $*"; }
step() { echo "== $1 $(date -u +%T)"; }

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
	as_frappe "rm -rf apps/$name && git init --quiet apps/$name &&
		git -C apps/$name fetch --quiet --depth 1 https://github.com/frappe/$name $ref &&
		git -C apps/$name checkout --quiet FETCH_HEAD"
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
# `helcim_%` the `_` is a wildcard, so a short prefix also counts other apps' fields (frappe-new-home-warranty
# f1348bd: supplier_incentives' `sup_%` matched `supplier…` fields). The names come back as JSON and are matched
# literally.
prefixed_fields() {
	local out
	out="$(as_frappe "bench --site $SITE execute frappe.get_all --kwargs \"{'doctype': 'Custom Field', 'pluck': 'fieldname', 'limit_page_length': 0}\"")" || { echo COUNT_FAILED; return; }
	# grep finds nothing on a clean site and exits 1; under pipefail that would end the gate, so `|| true`.
	{ printf '%s\n' "$out" | grep -oE "\"$1[A-Za-z0-9_]*\"" || true; } | wc -l
}
# One value from the site's database, printed alone; a failed or empty answer prints VALUE_FAILED.
site_value() {
	local out
	out="$(as_frappe "bench --site $SITE execute $1 --kwargs \"$2\"")" || { echo VALUE_FAILED; return; }
	out="$(printf '%s\n' "$out" | tail -1)"
	echo "${out:-VALUE_FAILED}"
}

step lint
python3 -m venv /tmp/lint
/tmp/lint/bin/pip install --quiet "ruff==$RUFF_VERSION"
(cd "$ROOT" && /tmp/lint/bin/ruff format --check . && /tmp/lint/bin/ruff check .)
# -m from the checkout, not -I: -I implies -P (Python 3.11+), which drops the checkout from sys.path.
(cd "$ROOT" && /tmp/lint/bin/python -m tools.validate_fixtures)
(cd "$ROOT" && /tmp/lint/bin/python -m tools.gen_fixtures --check)

step services
# The runners have no IPv6 egress, and Debian's mirrors answer AAAA first.
echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends mariadb-server redis-server >/dev/null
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

step apps
pin_app frappe "$FRAPPE_REF" "$FRAPPE_VERSION"
pin_app erpnext "$ERPNEXT_REF" "$ERPNEXT_VERSION"
# Everything under apps/ is written by the frappe user, the owner of the image's bench. A recursive chown of apps/
# afterwards would copy every file of the image's apps up into the container layer (711 MB and 30 minutes in D state
# on a busy runner, Frappe Vehicles on 58138, 2026-12-09).
as_frappe "git clone --quiet https://github.com/frappe/payments apps/payments &&
	git -C apps/payments checkout --quiet $PAYMENTS_REF && mkdir -p apps/$APP"
tar -C "$ROOT" --exclude=.git --exclude=.cache --exclude=.ruff_cache -cf - . | as_frappe "tar -C apps/$APP -xf -"
as_frappe "env/bin/pip install --quiet -e apps/frappe -e apps/erpnext -e apps/payments"
as_frappe "env/bin/pip install --quiet --no-deps -e apps/$APP"
as_frappe "env/bin/pip install --quiet unittest-xml-reporting==3.2.0 '$COVERAGE_SPEC'"
printf '%s\n' frappe erpnext payments "$APP" > "$BENCH_DIR/sites/apps.txt"
as_frappe "bench set-config -g db_host 127.0.0.1 && bench set-config -gp db_port $DB_PORT"
for key in redis_cache redis_queue redis_socketio; do
	as_frappe "bench set-config -g $key redis://127.0.0.1:$REDIS_PORT"
done
# The image keeps its built assets beside sites/ (a volume); email rendering reads sites/assets/assets.json.
as_frappe "ln -sfn $BENCH_DIR/assets sites/assets"

step install
as_frappe "bench new-site $SITE --db-root-password $DB_ROOT_PASSWORD --admin-password ci-admin --mariadb-user-host-login-scope=localhost --install-app erpnext --install-app payments --install-app $APP >/dev/null"
as_frappe "bench --site $SITE set-config allow_tests true"

step migrate
# Twice: the second run proves the fixtures and patches converge instead of piling up.
as_frappe "bench --site $SITE migrate >/dev/null"
doctypes_before="$(site_count "{'dt': 'DocType', 'filters': {'module': '$MODULE'}}")"
modified_before="$(site_value frappe.db.get_value "{'doctype': 'DocType', 'filters': 'Helcim Settings', 'fieldname': 'modified'}")"
as_frappe "bench --site $SITE migrate >/dev/null"
doctypes_after="$(site_count "{'dt': 'DocType', 'filters': {'module': '$MODULE'}}")"
modified_after="$(site_value frappe.db.get_value "{'doctype': 'DocType', 'filters': 'Helcim Settings', 'fieldname': 'modified'}")"
echo "helcim doctypes: $doctypes_before after one migrate, $doctypes_after after two; Helcim Settings modified $modified_before -> $modified_after"
[ "$doctypes_before" = "$doctypes_after" ] && [ "$doctypes_after" -gt 0 ] && [ "$modified_before" = "$modified_after" ] \
	|| { echo "MIGRATE_NOT_IDEMPOTENT"; exit 5; }

step tests
# Frappe's --coverage starts coverage.py with the app as its source; the rc file in sites/ (the command's working
# directory) turns on branch measurement and sets the report's rules.
cat > "$BENCH_DIR/sites/.coveragerc" <<'RC'
[run]
branch = True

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
as_frappe "bench --site $SITE run-tests --app $APP --coverage --junit-xml-output $JUNIT" 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}
set -e
# A run that discovered nothing exits 0 too: it only counts if tests ran, and every test defined in the tree ran.
grep -Eq "^Ran [1-9][0-9]* " "$LOG" || { echo "NO_TESTS_RAN"; rc=3; }
mapfile -t DEFINED_TESTS < <(grep -rhoP '^\s*def \Ktest_\w+' --include='test_*.py' "$ROOT/$APP" | sort -u)
for test in "${DEFINED_TESTS[@]}"; do
	grep -q "name=\"$test\"" "$JUNIT" 2>/dev/null || { echo "TEST_NOT_RUN $test"; rc=4; }
done
step coverage
if ! as_frappe "cd sites && ../env/bin/python -m coverage report --rcfile=.coveragerc"; then
	echo "COVERAGE_BELOW_100"
	[ "$rc" = 0 ] && rc=6
fi

step uninstall
if [ "$rc" = 0 ]; then
	as_frappe "bench --site $SITE uninstall-app $APP --yes --no-backup >/dev/null"
	left_fields="$(prefixed_fields helcim_)"
	left_module_fields="$(site_count "{'dt': 'Custom Field', 'filters': {'module': '$MODULE'}}")"
	left_doctypes="$(site_count "{'dt': 'DocType', 'filters': {'module': '$MODULE'}}")"
	echo "after uninstall: $left_fields helcim_ fields, $left_module_fields module fields, $left_doctypes doctypes"
	[ "$left_fields" = 0 ] && [ "$left_module_fields" = 0 ] && [ "$left_doctypes" = 0 ] ||
		{ echo "UNINSTALL_LEFT_BEHIND"; rc=7; }
fi

echo "== RESULT rc=$rc tests_defined=${#DEFINED_TESTS[@]} $(date -u +%T)"
exit "$rc"
}
