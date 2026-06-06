"""Tests for AppSettings."""

from rootcause.utils.settings import AppSettings


def test_settings_defaults():
    settings = AppSettings()
    assert settings.notifications_enabled is True
    assert settings.auto_scan_on_startup is False


def test_settings_roundtrip():
    settings = AppSettings()
    settings.auto_scan_on_startup = True
    settings.notifications_enabled = False
    reloaded = AppSettings()
    assert reloaded.auto_scan_on_startup is True
    assert reloaded.notifications_enabled is False
    # restore defaults for other tests
    settings.auto_scan_on_startup = False
    settings.notifications_enabled = True
