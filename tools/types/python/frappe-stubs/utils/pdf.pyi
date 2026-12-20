# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/pdf.py (frappe v16.62.2, MIT): only the names the in-house apps use.
from collections.abc import Mapping
from typing import overload

from pypdf import PdfWriter

# pdf.py:486. True when the PDF carries JavaScript.
def pdf_contains_js(file_content: bytes) -> bool: ...

# pdf.py:110. With an output writer the pages are appended to it and it is returned (pdf.py:150-152); otherwise the
# PDF's bytes come back (pdf.py:162).
@overload
def get_pdf(html: str, options: Mapping[str, object] | None = ..., output: None = ..., smart_shrinking: bool = ...) -> bytes: ...
@overload
def get_pdf(html: str, options: Mapping[str, object] | None, output: PdfWriter, smart_shrinking: bool = ...) -> PdfWriter: ...
@overload
def get_pdf(html: str, options: Mapping[str, object] | None = ..., *, output: PdfWriter, smart_shrinking: bool = ...) -> PdfWriter: ...
