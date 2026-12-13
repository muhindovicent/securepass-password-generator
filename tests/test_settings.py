"""Tests for the settings service."""

from __future__ import annotations

from securepass.services.settings import AppSettings, SettingsService


class TestSettingsService:
    def test_defaults(self, temp_settings_path):
        svc = SettingsService(settings_path=temp_settings_path)
        settings = svc.load()
        assert isinstance(settings, AppSettings)
        assert settings.default_length == 16

    def test_save_and_load(self, temp_settings_path):
        svc = SettingsService(settings_path=temp_settings_path)
        settings = AppSettings(default_length=20, clipboard_clear_seconds=60)
        assert svc.save(settings) is True
        loaded = svc.load()
        assert loaded.default_length == 20
        assert loaded.clipboard_clear_seconds == 60

    def test_corrupted_file(self, temp_settings_path):
        temp_settings_path.write_text("{not valid json")
        svc = SettingsService(settings_path=temp_settings_path)
        settings = svc.load()
        assert isinstance(settings, AppSettings)
        assert settings.default_length == 16  # default

    def test_never_contains_secrets(self, temp_settings_path):
        svc = SettingsService(settings_path=temp_settings_path)
        assert svc.contains_secrets is False

    def test_reset(self, temp_settings_path):
        svc = SettingsService(settings_path=temp_settings_path)
        svc.save(AppSettings(default_length=99))
        reset = svc.reset()
        assert reset.default_length == 16

    def test_from_dict_ignores_unknown(self):
        settings = AppSettings.from_dict(
            {"default_length": 10, "unknown_field": "ignored"}
        )
        assert settings.default_length == 10


class TestAppSettings:
    def test_to_dict(self):
        s = AppSettings()
        d = s.to_dict()
        assert "default_length" in d
        assert "password" not in str(d).lower()
