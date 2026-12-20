# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/page_renderers/base_renderer.py (frappe v16.62.2, MIT): the whole class.
from collections.abc import Mapping

from werkzeug.wrappers import Response

# base_renderer.py:6. Subclasses answer can_render for the request path and build the response in render. The base class
# raises NotImplementedError from both (the source leaves them unannotated); here they carry the types every override
# has, so that an override returning bool and Response is a valid one.
class BaseRenderer:
	headers: Mapping[str, object] | None
	http_status_code: int
	path: str
	basepath: str
	basename: str
	name: str
	route: str
	file_dir: str | None
	def __init__(self, path: str | None = ..., http_status_code: int | None = ...) -> None: ...
	def can_render(self) -> bool: ...
	def render(self) -> Response: ...
	def build_response(self, data: str | bytes | Mapping[str, object], http_status_code: int | None = ..., headers: Mapping[str, object] | None = ...) -> Response: ...
