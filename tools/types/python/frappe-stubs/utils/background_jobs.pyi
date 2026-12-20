# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/background_jobs.py (frappe v16.62.2, MIT): the names the in-house apps use.
# enqueue (background_jobs.py:121) returns the rq Job it queues, or, with now=True or is_async=False, whatever the
# method returns (frappe.call); the rq Job class is not otherwise named, so the result is object.
from collections.abc import Callable

def enqueue(
	method: str | Callable[..., object],
	queue: str = ...,
	timeout: int | None = ...,
	event: str | None = ...,
	is_async: bool = ...,
	job_name: str | None = ...,
	now: bool = ...,
	enqueue_after_commit: bool = ...,
	*,
	on_success: Callable[..., object] | None = ...,
	on_failure: Callable[..., object] | None = ...,
	at_front: bool = ...,
	job_id: str | None = ...,
	deduplicate: bool = ...,
	at_front_when_starved: bool = ...,
	**kwargs: object,
) -> object: ...
# background_jobs.py:258. Returns enqueue(...)'s result.
def enqueue_doc(doctype: str, name: str | None = ..., method: str | None = ..., queue: str = ..., timeout: int = ..., now: bool = ..., **kwargs: object) -> object: ...
def is_job_enqueued(job_id: str) -> bool: ...
