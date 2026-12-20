# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/realtime/__init__.py (frappe v16.62.2, MIT): publish_realtime and publish_progress, which
# frappe/__init__.py re-exports. publish_realtime's `message: dict` is a bare dict in the source: a mapping of str to
# anything (it is JSON for the client). The body adds a task_id key to it when the call has one (L.66-67).
from collections.abc import Mapping

# realtime/__init__.py:19.
def publish_progress(percent: float, title: str | None = ..., doctype: str | None = ..., docname: str | None = ..., description: str | None = ..., task_id: str | None = ...) -> None: ...

# realtime/__init__.py:30. Returns nothing (it emits or queues the message).
def publish_realtime(
	event: str | None = ...,
	message: Mapping[str, object] | None = ...,
	room: str | None = ...,
	user: str | None = ...,
	doctype: str | None = ...,
	docname: str | None = ...,
	task_id: str | None = ...,
	after_commit: bool = ...,
) -> None: ...
