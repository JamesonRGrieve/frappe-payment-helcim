# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub of frappe/types/DF.py (frappe v16.62.2, MIT): its DocField type aliases, copied as they are. Literal is
# re-exported, as the doctype type blocks Frappe generates write DF.Literal[...].
from datetime import date, datetime, time
from typing import Literal as Literal

# DocField types
Data = str
Text = str
Autocomplete = Data
Attach = Data
AttachImage = Data
Barcode = Data
Check = bool | int
Code = Text
Color = str
Currency = float
Date = str | date
Datetime = str | datetime
Duration = int
DynamicLink = Data
Float = float
Geolocation = Text
HTMLEditor = Text
Icon = Data
Image = Data
Int = int
JSON = Text
Link = Data
LongInt = int
LongText = Text
MarkdownEditor = Text
Password = Data
Percent = float
Phone = Data
ReadOnly = Data
Rating = float
Select = Literal
Signature = Text
SmallText = Text
TextEditor = Text
Time = str | time
Table = list
TableMultiSelect = list
