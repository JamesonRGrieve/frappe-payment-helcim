# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, hand-typed from frappe/api/__init__.py (frappe v16.62.2, MIT): the /api entry point.
from enum import Enum

from werkzeug.routing import Map
from werkzeug.wrappers import Request, Response

class ApiVersion(str, Enum):
	V1 = "v1"
	V2 = "v2"

API_URL_MAP: Map

def handle(request: Request) -> Response: ...
def get_api_version() -> ApiVersion | None: ...
