from __future__ import annotations

import unittest
from pathlib import Path

from render_start import validate_bootstrap_configuration
from settings import Settings, SettingsError


class HostedDemoSettingsTests(unittest.TestCase):
    def env(self, **updates):
        values = {
            "HEALTHOPS_ENV": "development",
            "HEALTHOPS_HOST": "0.0.0.0",
            "HEALTHOPS_HOSTED_DEMO": "true",
            "HEALTHOPS_BOOTSTRAP_TOKEN": "x" * 48,
            "HEALTHOPS_PORT": "10000",
            "HEALTHOPS_DATA_DIR": "/tmp/healthops-data",
            "HEALTHOPS_LLM_ENABLED": "false",
        }
        values.update(updates)
        return values

    def test_explicit_hosted_demo_allows_public_bind(self):
        settings = Settings.from_env(self.env(), base_dir=Path.cwd())
        self.assertTrue(settings.hosted_demo)
        self.assertEqual(settings.host, "0.0.0.0")
        self.assertFalse(settings.llm_enabled)

    def test_public_bind_without_demo_flag_is_rejected(self):
        with self.assertRaises(SettingsError):
            Settings.from_env(self.env(HEALTHOPS_HOSTED_DEMO="false"))

    def test_short_bootstrap_token_is_rejected_by_settings(self):
        with self.assertRaisesRegex(SettingsError, "at least 32"):
            Settings.from_env(self.env(HEALTHOPS_BOOTSTRAP_TOKEN="short"))

    def test_hosted_demo_settings_allow_missing_token_after_setup(self):
        settings = Settings.from_env(
            self.env(HEALTHOPS_BOOTSTRAP_TOKEN=""), base_dir=Path.cwd()
        )
        self.assertTrue(settings.hosted_demo)

    def test_hosted_demo_requires_development_environment(self):
        with self.assertRaises(SettingsError):
            Settings.from_env(self.env(HEALTHOPS_ENV="test"))

    def test_production_still_rejected(self):
        with self.assertRaises(SettingsError):
            Settings.from_env(self.env(HEALTHOPS_ENV="production"))

    def test_bootstrap_token_required_while_first_owner_setup_is_pending(self):
        with self.assertRaisesRegex(RuntimeError, "required until the first owner"):
            validate_bootstrap_configuration("", setup_required=True)

    def test_missing_token_allowed_after_first_owner_exists(self):
        validate_bootstrap_configuration("", setup_required=False)

    def test_strong_token_allowed_during_first_owner_setup(self):
        validate_bootstrap_configuration("x" * 48, setup_required=True)

    def test_short_token_rejected_even_after_setup(self):
        with self.assertRaisesRegex(RuntimeError, "at least 32"):
            validate_bootstrap_configuration("short", setup_required=False)


if __name__ == "__main__":
    unittest.main()
