import importlib
import os
import unittest
from unittest import mock

from summarizer import config


class ConfigTest(unittest.TestCase):
    def reload(self, env):
        with mock.patch.dict(os.environ, env, clear=True):
            return importlib.reload(config)

    def tearDown(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            importlib.reload(config)

    def test_defaults(self):
        cfg = self.reload({})
        self.assertEqual(cfg.LMSTUDIO_BASE_URL, "http://localhost:1234/v1")
        self.assertEqual(cfg.LMSTUDIO_HOST, "localhost:1234")
        self.assertEqual(cfg.LMSTUDIO_MODEL, "")
        self.assertEqual(cfg.LMSTUDIO_CONTEXT_LENGTH, 16384)

    def test_env_overrides(self):
        cfg = self.reload({
            "LMSTUDIO_BASE_URL": "http://host:9/v1",
            "LMSTUDIO_HOST": "host:9",
            "LMSTUDIO_MODEL": "qwen",
            "LMSTUDIO_CONTEXT_LENGTH": "4096",
        })
        self.assertEqual(cfg.LMSTUDIO_BASE_URL, "http://host:9/v1")
        self.assertEqual(cfg.LMSTUDIO_HOST, "host:9")
        self.assertEqual(cfg.LMSTUDIO_MODEL, "qwen")
        self.assertEqual(cfg.LMSTUDIO_CONTEXT_LENGTH, 4096)


if __name__ == "__main__":
    unittest.main()
