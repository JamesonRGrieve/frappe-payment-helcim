# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub written from frappe/tests/classes/mocked_request_test_case.py (frappe v16.62.2, MIT), for the same reason as
# the ones beside it.
import logging

from responses import RequestsMock

from .integration_test_case import IntegrationTestCase

logger: logging.Logger

class MockedRequestTestCase(IntegrationTestCase):
	responses: RequestsMock
	def setUp(self) -> None: ...
