# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/jinja.py (frappe v16.62.2, MIT): the public functions frappe/__init__.py re-exports
# (render_template, get_template, get_jenv, get_jloader, get_email_from_template) and validate_template. The source
# leaves their parameters unannotated; types here are read from the body.
from collections.abc import Mapping

from jinja2 import BaseLoader, Template
from jinja2.sandbox import SandboxedEnvironment

# jinja.py:9. restrict_globals None means "as the site's render-exec setting says" (is_render_exec_enabled).
def get_jenv(*, restrict_globals: bool | None = ...) -> SandboxedEnvironment: ...

# jinja.py:72. jenv.get_template(path): raises TemplateNotFound for a missing one.
def get_template(path: str) -> Template: ...

# jinja.py:79. (HTML, plain text or None when there is no .txt); a missing .html raises TemplateNotFound.
def get_email_from_template(name: str, args: Mapping[str, object] | None) -> tuple[str, str | None]: ...

# jinja.py:96. Throws on a syntax error; returns nothing.
def validate_template(html: str | None, restrict_globals: bool | None = ...) -> None: ...

# jinja.py:111. "" for an empty template (L.120-121); otherwise compiled_template.render(...), a str. Rendering errors
# are thrown (_throw_render_error), not returned.
def render_template(
	template: str | None,
	context: Mapping[str, object] | None = ...,
	is_path: bool | None = ...,
	safe_render: bool = ...,
	*,
	restrict_globals: bool | None = ...,
) -> str: ...

# jinja.py:190. A ChoiceLoader over the installed apps' template folders.
def get_jloader() -> BaseLoader: ...
