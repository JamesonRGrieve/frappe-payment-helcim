# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/utils.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping

from werkzeug.wrappers import Response

def clear_website_cache(path: str | None = ...) -> None: ...

# utils.py:567. A werkzeug Response: a dict is sent as JSON, any other data as the page body (type by path or text/html).
def build_response(path: str, data: str | bytes | Mapping[str, object], http_status_code: int, headers: Mapping[str, object] | None = ...) -> Response: ...
