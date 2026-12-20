# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/print_utils.py (frappe v16.62.2, MIT): get_print and attach_print, which
# frappe/__init__.py re-exports. The source leaves their parameters unannotated; types here are read from the body.
from collections.abc import Mapping
from typing import Literal, TypedDict, overload

from pypdf import PdfWriter

from frappe.model.document import Document

type _PdfGenerator = Literal["wkhtmltopdf", "chrome", "PlutoPrint", "Typst", "WeasyPrint"]

# print_utils.py:85. Without as_pdf the rendered HTML (printview's response body, decoded: L.152-153). With as_pdf
# the PDF's bytes, or the writer passed as output with the pages added (L.138-148, 200-204): the pdf_generator hooks
# are documented to return the PDF, and bytes are what the code treats them as.
@overload
def get_print(
	doctype: str | None = ...,
	name: str | None = ...,
	print_format: str | None = ...,
	style: str | None = ...,
	as_pdf: Literal[False, 0] = ...,
	doc: Document | None = ...,
	output: PdfWriter | None = ...,
	no_letterhead: bool | int = ...,
	password: str | None = ...,
	pdf_options: Mapping[str, object] | None = ...,
	letterhead: str | None = ...,
	pdf_generator: _PdfGenerator | None = ...,
	settings: str | Mapping[str, object] | None = ...,
) -> str: ...
@overload
def get_print(
	doctype: str | None = ...,
	name: str | None = ...,
	print_format: str | None = ...,
	style: str | None = ...,
	*,
	as_pdf: Literal[True, 1],
	doc: Document | None = ...,
	output: None = ...,
	no_letterhead: bool | int = ...,
	password: str | None = ...,
	pdf_options: Mapping[str, object] | None = ...,
	letterhead: str | None = ...,
	pdf_generator: _PdfGenerator | None = ...,
	settings: str | Mapping[str, object] | None = ...,
) -> bytes: ...
@overload
def get_print(
	doctype: str | None = ...,
	name: str | None = ...,
	print_format: str | None = ...,
	style: str | None = ...,
	*,
	as_pdf: Literal[True, 1],
	doc: Document | None = ...,
	output: PdfWriter,
	no_letterhead: bool | int = ...,
	password: str | None = ...,
	pdf_options: Mapping[str, object] | None = ...,
	letterhead: str | None = ...,
	pdf_generator: _PdfGenerator | None = ...,
	settings: str | Mapping[str, object] | None = ...,
) -> PdfWriter: ...
@overload
def get_print(
	doctype: str | None = ...,
	name: str | None = ...,
	print_format: str | None = ...,
	style: str | None = ...,
	as_pdf: bool | int = ...,
	doc: Document | None = ...,
	output: PdfWriter | None = ...,
	no_letterhead: bool | int = ...,
	password: str | None = ...,
	pdf_options: Mapping[str, object] | None = ...,
	letterhead: str | None = ...,
	pdf_generator: _PdfGenerator | None = ...,
	settings: str | Mapping[str, object] | None = ...,
) -> str | bytes | PdfWriter: ...

class AttachedPrint(TypedDict):
	fname: str
	fcontent: str | bytes

# print_utils.py:247. {"fname": ..., "fcontent": ...} (L.337): the PDF's bytes, or the HTML when Print Settings
# does not send PDFs; "" is the content's initial value.
def attach_print(
	doctype: str | None,
	name: str | None,
	file_name: str | None = ...,
	print_format: str | None = ...,
	style: str | None = ...,
	html: str | None = ...,
	doc: Document | None = ...,
	lang: str | None = ...,
	print_letterhead: bool = ...,
	password: str | None = ...,
	letterhead: str | None = ...,
	settings: str | Mapping[str, object] | None = ...,
) -> AttachedPrint: ...
