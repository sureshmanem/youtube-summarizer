import unittest
from unittest import mock

from summarizer import lmstudio_models


def loaded(identifier, ctx):
    m = mock.Mock(identifier=identifier)
    m.get_context_length.return_value = ctx
    return m


class LMStudioModelsTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(lmstudio_models.lms, "Client")
        self.client_cls = patcher.start()
        self.addCleanup(patcher.stop)
        self.client = self.client_cls.return_value.__enter__.return_value

    def test_server_available(self):
        with mock.patch.object(lmstudio_models.lms.Client, "is_valid_api_host", return_value=True, create=True) as valid:
            self.assertTrue(lmstudio_models.server_available())
        valid.assert_called_once_with(lmstudio_models.LMSTUDIO_HOST)

    def test_list_models_sorted(self):
        self.client.llm.list_downloaded.return_value = [mock.Mock(model_key="b"), mock.Mock(model_key="a")]
        self.assertEqual(lmstudio_models.list_models(), ["a", "b"])

    def test_loaded_models_maps_context(self):
        self.client.llm.list_loaded.return_value = [loaded("m1", 4096), loaded("m2", 8192)]
        self.assertEqual(lmstudio_models.loaded_models(), {"m1": 4096, "m2": 8192})

    def test_ensure_loaded_reuses_matching_instance(self):
        self.client.llm.list_loaded.return_value = [loaded("m", 4096)]
        self.assertEqual(lmstudio_models.ensure_loaded("m", 4096), "m")
        self.client.llm.load_new_instance.assert_not_called()

    def test_ensure_loaded_reloads_on_context_change(self):
        old = loaded("m", 2048)
        self.client.llm.list_loaded.return_value = [old]
        self.client.llm.load_new_instance.return_value = mock.Mock(identifier="m")
        self.assertEqual(lmstudio_models.ensure_loaded("m", 4096), "m")
        old.unload.assert_called_once()
        self.client.llm.load_new_instance.assert_called_once_with("m", config={"contextLength": 4096})

    def test_ensure_loaded_loads_when_absent(self):
        self.client.llm.list_loaded.return_value = []
        self.client.llm.load_new_instance.return_value = mock.Mock(identifier="new")
        self.assertEqual(lmstudio_models.ensure_loaded("m", 4096), "new")

    def test_unload(self):
        lmstudio_models.unload("m")
        self.client.llm.unload.assert_called_once_with("m")


if __name__ == "__main__":
    unittest.main()
