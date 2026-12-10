#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Runs tools/ci.sh, the same gate the Forgejo workflow runs, in a throwaway podman container on a build runner,
# for iterating under a Chief of Staff GO (Zephyrex SOP → Build Runner Budget). Launch it inside the granted scope:
#
#   PORT_BASE=<first granted port> systemd-run --user --scope -p MemoryMax=<cap> -p MemorySwapMax=0 nice -n 19 ionice -c3 \
#     taskset -a -c "$(/var/cache/runner/bin/lane-cores <lane>)" bash tools/runner-ci.sh <granted sha> <result dir>
#
# Never pass --unit: the start check accepts only a run-*.scope. The job tests the granted commit in place, in the
# app's main checkout over the runner's NFS Source mount, with no export or copy (Git and Commits → No snapshots,
# qq #107: "In the repo only"). It refuses to start unless the SHA is a full commit id, the checkout's HEAD is that
# commit and no tracked file differs from it, and it checks the same again at the end: nobody touches the tree until
# DONE. The checkout is mounted read-only at its own path, ci.sh reads only tracked files and writes nothing there,
# and the job works in the container's own /tmp (Bench Gotchas: a container must not run in a read-only mount).
# The podman root and runroot are per job on local /var/tmp and hold only the job's container layer: the image
# comes read-only from the runner's shared store (CI_IMAGE_STORE, default /var/tmp/ci-images), pulled into it by
# digest once, under a lock, by whichever job needs it first, so concurrent jobs don't each extract gigabytes.
# --cgroups=disabled keeps the container inside this job's scope, and the start check stops the job if the container's
# processes are anywhere else.
# Rootless podman keeps the user's namespaces alive through one pause process per user, started by whichever podman
# call finds none, as a child of that call. Started inside a job's scope, it keeps the scope active and its lane cores
# pinned after the job ends (moneris-ci-1 on 58133, 2026-12-09), and other jobs may be using it, so no job may kill it.
# Before its first podman call the job makes sure the pause process lives outside every job scope: in the user unit
# podman-pause.service, a oneshot that stays active, so the pause process it starts is never killed by its exit.
pause_process_outside_scope() {
	local scope="$1" result="$2" pid_file pid cgroup
	pid_file="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/libpod/tmp/pause.pid"
	pid="$(cat "$pid_file" 2>/dev/null)"
	if [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; then
		if systemctl --user cat podman-pause.service >/dev/null 2>&1; then
			systemctl --user restart podman-pause.service
		else
			systemd-run --user --quiet --unit=podman-pause -p Type=oneshot -p RemainAfterExit=yes podman unshare true
		fi
		pid="$(cat "$pid_file" 2>/dev/null)"
	fi
	cgroup="$(cut -d: -f3 "/proc/$pid/cgroup" 2>/dev/null)"
	case "$cgroup" in
	"" | "$scope" | "$scope"/*)
		echo "pause process: FAIL, ${pid:-none} in ${cgroup:-no cgroup}" | tee -a "$result/summary.txt"
		return 1
		;;
	*/run-*.scope | */run-*.scope/*)
		echo "pause process: $pid in another job's scope $cgroup; left alone" | tee -a "$result/summary.txt"
		;;
	*) echo "pause process: $pid in $cgroup" | tee -a "$result/summary.txt" ;;
	esac
}

main() {
	set -uo pipefail
	local checkout sha result job podman_root run_root name image status
	checkout="${APP_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
	sha="${1:?usage: PORT_BASE=<first granted port> $0 <granted sha> <result dir>}"
	result="${2:?usage: PORT_BASE=<first granted port> $0 <granted sha> <result dir>}"
	local port_base="${PORT_BASE:?PORT_BASE is the first port of the granted block}"
	# The job is named for the app, from ci.sh's APP knob, so concurrent jobs on a runner read apart.
	job="$(sed -n 's/^APP=//p' "$checkout/tools/ci.sh" | head -n1 | tr _ -)-ci-$$"
	podman_root="/var/tmp/$job/root"
	run_root="/var/tmp/$job/run"
	name="$job-bench"
	mkdir -p "$result" "$podman_root" "$run_root"
	local store="${CI_IMAGE_STORE:-/var/tmp/ci-images}"
	mkdir -p "$store/root" "$store/run"
	p() { podman --root "$podman_root" --runroot "$run_root" --storage-opt "overlay.additionalimagestore=$store/root" "$@"; }
	store_podman() { podman --root "$store/root" --runroot "$store/run" "$@"; }
	# The trap runs after main returns, when its locals are gone (under set -u it would stop at the first one and
	# leave the container running), so set_cleanup writes the values into it. It removes the container with the same
	# store options the job used (without the additional image store podman can't open a container whose image lives
	# there). It can't rely on podman alone: when the runner's podman pause process is replaced during the job, which
	# happens every few minutes on a busy runner, podman can no longer manage the job's container ("Refreshing
	# container …: acquiring lock …: file exists"). So if the container's init, recorded at the start check, is still
	# alive in this scope after the removal, the trap kills it, which ends every process in the container's PID
	# namespace, MariaDB and Redis included. The job root is unmounted and removed inside the user namespace. No
	# `podman system reset`: the image lives in the shared store, and the job root goes with rm.
	set_cleanup() {
		local init_pid="$1" opts quoted
		printf -v opts -- '--root %q --runroot %q --storage-opt %q' "$podman_root" "$run_root" \
			"overlay.additionalimagestore=$store/root"
		printf -v quoted 'podman %s rm -f -t 5 %q >/dev/null 2>&1; ' "$opts" "$name"
		printf -v quoted '%sif [ %q -gt 0 ] && grep -qF %q /proc/%q/cgroup 2>/dev/null; then ' \
			"$quoted" "$init_pid" "$scope" "$init_pid"
		printf -v quoted '%secho "cleanup: podman left %q running; killing its init %q" >&2; kill -9 %q; fi; ' \
			"$quoted" "$name" "$init_pid" "$init_pid"
		printf -v quoted '%spodman unshare sh -c %q' "$quoted" \
			"umount -l '$podman_root/overlay' 2>/dev/null; rm -rf '/var/tmp/$job'"
		trap "$quoted" EXIT
	}
	local scope
	scope="$(cut -d: -f3 /proc/self/cgroup)"
	set_cleanup 0

	# The checkout is at the granted commit and no tracked file differs from it. Untracked files don't matter: ci.sh
	# reads tracked files only.
	at_granted_commit() {
		[[ "$sha" =~ ^[0-9a-f]{40}$ ]] && [ "$(git -C "$checkout" rev-parse --verify --quiet HEAD)" = "$sha" ] &&
			[ -z "$(git --no-optional-locks -C "$checkout" status --porcelain --untracked-files=no)" ]
	}
	if ! at_granted_commit; then
		echo "checkout: FAIL, $checkout is not clean at $sha (HEAD $(git -C "$checkout" rev-parse --short HEAD))" |
			tee "$result/summary.txt"
		return 1
	fi
	echo "checkout: $checkout at $sha" | tee "$result/summary.txt"
	image="$(git -C "$checkout" show "$sha:.forgejo/workflows/ci.yml" | sed -n 's/^ *image: *//p')"

	local port
	for port in "$port_base" "$((port_base + 1))"; do
		if ss -ltnH "sport = :$port" | grep -q .; then
			echo "port $port is already in use" | tee -a "$result/summary.txt"
			return 1
		fi
	done

	case "$scope" in
	*/run-*.scope) ;;
	*)
		echo "job is not in a run-*.scope: $scope" | tee -a "$result/summary.txt"
		return 1
		;;
	esac

	echo "image: $image" | tee -a "$result/summary.txt"
	pause_process_outside_scope "$scope" "$result" || return 1
	# Pull into the shared store only when the digest isn't there yet; the lock stops two jobs pulling it at once.
	(
		flock 9
		store_podman image exists "$image" || store_podman pull --quiet "$image" >/dev/null
	) 9>"$store/pull.lock" || { echo "pull: FAIL" | tee -a "$result/summary.txt"; return 1; }
	p image exists "$image" || { echo "image store: $image not visible to the job" | tee -a "$result/summary.txt"; return 1; }
	echo "image store: $store" | tee -a "$result/summary.txt"
	p run -d --cgroups=disabled --name "$name" --network=host --user 0 -w /tmp \
		-v "$checkout:$checkout:ro" --entrypoint sleep "$image" infinity >/dev/null || return 1

	# Start check (Build Runner Budget → Rootless Podman): the container's processes are in this job's scope.
	local pid container_cgroup
	pid="$(p inspect -f '{{.State.Pid}}' "$name")"
	set_cleanup "$pid"
	container_cgroup="$(cut -d: -f3 "/proc/$pid/cgroup")"
	case "$container_cgroup" in
	"$scope" | "$scope"/*) echo "start check: container in $container_cgroup" | tee -a "$result/summary.txt" ;;
	*)
		echo "start check: FAIL, container in $container_cgroup, not $scope" | tee -a "$result/summary.txt"
		return 1
		;;
	esac

	# ci.sh finds the checkout from its own path and installs the app's tracked files into the container's bench.
	p exec -e DB_PORT="$port_base" -e REDIS_PORT="$((port_base + 1))" "$name" \
		bash "$checkout/tools/ci.sh" >"$result/ci.log" 2>&1
	status=$?
	if ! at_granted_commit; then
		echo "TREE_MOVED: $checkout changed during the run; this result proves nothing" | tee -a "$result/ci.log"
		status=9
	fi
	grep -E "^(== |Ran |OK|FAILED|TOTAL|[A-Z_]+_[A-Z_]+|[a-z_]+ state \(|[a-z_]+ fields: |   [0-9]{2}:|after uninstall|TEST_NOT_RUN|TREE_MOVED)" "$result/ci.log" \
		>>"$result/summary.txt"
	echo "ci.sh rc=$status" | tee -a "$result/summary.txt"
	echo "memory peak: $(cat "/sys/fs/cgroup$scope/memory.peak")" | tee -a "$result/summary.txt"
	# The transient scope is gone once the job ends, so its cap and events go into the result directory now: every
	# DONE reports the OOM counts from memory.txt.
	{
		echo "memory peak: $(cat "/sys/fs/cgroup$scope/memory.peak")"
		echo "memory max: $(cat "/sys/fs/cgroup$scope/memory.max")"
		echo "memory swap max: $(cat "/sys/fs/cgroup$scope/memory.swap.max")"
		echo "memory events: $(paste -sd' ' "/sys/fs/cgroup$scope/memory.events")"
	} | tee "$result/memory.txt" | tail -3 >>"$result/summary.txt"
	return "$status"
}
# One line, so bash has read all of it before main runs and never reads this file again: the checkout is on an NFS
# mount on the runners, and a file replaced during the run makes that read fail with "Stale file handle", which ends
# the job before its EXIT trap runs.
main "$@"; exit "$?"
