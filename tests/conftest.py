# SPDX-License-Identifier: AGPL-3.0-or-later
"""The pure suite (tools/ci.sh's PURE_TESTS) imports the repo's tools package, so the repo root goes on sys.path."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
