"""
test_app.py - Test Runner Entrypoint
------------------------------------
Forwards test execution to the comprehensive test suite in tests/test_app.py.
Allows running:
    python -m unittest test_app.py
    python -m unittest tests/test_app.py
    python -m unittest discover tests
"""

import unittest
from tests.test_app import TestTeamsReplyAssistant

if __name__ == "__main__":
    unittest.main()
