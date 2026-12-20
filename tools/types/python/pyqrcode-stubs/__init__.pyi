# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of pyqrcode 1.2.1 (BSD), which Frappe installs: only what the in-house apps draw labels with.
from typing import IO

class QRCode:
	def svg(
		self,
		file: str | IO[bytes],
		scale: float = ...,
		module_color: str | None = ...,
		background: str | None = ...,
		quiet_zone: int = ...,
		xmldecl: bool = ...,
		svgns: bool = ...,
		title: str | None = ...,
		svgclass: str | None = ...,
		lineclass: str | None = ...,
		omithw: bool = ...,
		debug: bool = ...,
	) -> None: ...

def create(
	content: str | bytes,
	error: str = ...,
	version: int | None = ...,
	mode: str | None = ...,
	encoding: str | None = ...,
) -> QRCode: ...
