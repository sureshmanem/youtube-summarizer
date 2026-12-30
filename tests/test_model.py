import unittest
from unittest import mock

from summarizer import model


class StripReasoningTest(unittest.TestCase):
    def test_removes_think_block(self):
        self.assertEqual(model.strip_reasoning("<think>hmm</think>\n\nAnswer "), "Answer")

    def test_plain_text_unchanged(self):
        self.assertEqual(model.strip_reasoning("  Answer "), "Answer")


class PromptTest(unittest.TestCase):
    def test_prompt_includes_transcript(self):
        text = model.prompt.format(transcript="hello world")
        self.assertIn("hello world", text)


class SummarizeTest(unittest.TestCase):
    def test_summarize_uses_model_and_strips_reasoning(self):
        from langchain_core.language_models.fake_chat_models import FakeListChatModel

        fake = FakeListChatModel(responses=["<think>x</think>Summary"])
        with mock.patch.object(model, "ChatOpenAI", return_value=fake) as chat:
            result = model.summarize("some transcript", "my-model")
        self.assertEqual(result, "Summary")
        self.assertEqual(chat.call_args.kwargs["model"], "my-model")
        self.assertEqual(chat.call_args.kwargs["base_url"], model.LMSTUDIO_BASE_URL)


if __name__ == "__main__":
    unittest.main()
