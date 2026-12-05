from __future__ import annotations

import unittest
from pathlib import Path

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

    def test_hosted_demo_requires_long_bootstrap_token(self):
        with self.assertRaisesRegex(SettingsError, "at least 32"):
            Settings.from_env(self.env(HEALTHOPS_BOOTSTRAP_TOKEN="short"))

    def test_hosted_demo_requires_development_environment(self):
        with self.assertRaises(SettingsError):
            Settings.from_env(self.env(HEALTHOPS_ENV="test"))

    def test_production_still_rejected(self):
        with self.assertRaises(SettingsError):
            Settings.from_env(self.env(HEALTHOPS_ENV="production"))


if __name__ == "__main__":
    unittest.main()
