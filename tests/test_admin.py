"""Tests for admin utility."""

import sys
from unittest.mock import patch

from rootcause.utils.admin import is_admin


def test_is_admin_false_on_non_windows():
    with patch.object(sys, "platform", "linux"):
        assert is_admin() is False
