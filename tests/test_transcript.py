import os
import subprocess
import tempfile
import unittest
from unittest import mock

from youtube_transcript_api._errors import TranscriptsDisabled

from summarizer import transcript


class GetVideoIdTest(unittest.TestCase):
    def test_extracts_id_after_equals(self):
        self.assertEqual(transcript.get_videoid("https://www.youtube.com/watch?v=abc123"), "abc123")


class DownloaderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        cwd = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, cwd)
        os.makedirs("downloads")

    def test_existing_file_skips_download(self):
        open(os.path.join("downloads", "abc.wav"), "w").close()
        with mock.patch.object(transcript.subprocess, "run") as run:
            path = transcript.downloader_mp3("https://youtu.be/x?v=abc")
        run.assert_not_called()
        self.assertEqual(path, os.path.join("downloads", "abc.wav"))

    def test_missing_file_runs_yt_dlp(self):
        with mock.patch.object(transcript.subprocess, "run") as run:
            transcript.downloader_mp3("https://youtu.be/x?v=abc")
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[0], "yt-dlp")
        self.assertIn("wav", cmd)
        self.assertEqual(cmd[-1], "https://youtu.be/x?v=abc")

    def test_download_failure_is_swallowed(self):
        err = subprocess.CalledProcessError(1, "yt-dlp")
        with mock.patch.object(transcript.subprocess, "run", side_effect=err):
            path = transcript.downloader_mp3("https://youtu.be/x?v=abc")
        self.assertTrue(path.endswith("abc.wav"))


class TranscribeTest(unittest.TestCase):
    def test_returns_whisper_text(self):
        whisper_model = mock.Mock()
        whisper_model.transcribe.return_value = {"text": "spoken words"}
        with mock.patch.object(transcript, "downloader_mp3", return_value="a.wav"), \
             mock.patch.object(transcript.whisper, "load_model", return_value=whisper_model):
            self.assertEqual(transcript.transcribe_mp3("link"), "spoken words")
        whisper_model.transcribe.assert_called_once_with("a.wav")


class GetTranscriptTest(unittest.TestCase):
    def test_uses_captions_when_available(self):
        api = mock.Mock()
        with mock.patch.object(transcript, "YouTubeTranscriptApi", return_value=api), \
             mock.patch.object(transcript, "TextFormatter") as fmt:
            fmt.return_value.format_transcript.return_value = "caption text"
            self.assertEqual(transcript.get_transcript("https://y/watch?v=abc"), "caption text")
        api.fetch.assert_called_once_with("abc")

    def test_falls_back_to_whisper_when_disabled(self):
        api = mock.Mock()
        api.fetch.side_effect = TranscriptsDisabled("abc")
        with mock.patch.object(transcript, "YouTubeTranscriptApi", return_value=api), \
             mock.patch.object(transcript, "transcribe_mp3", return_value="whisper text") as tr:
            self.assertEqual(transcript.get_transcript("https://y/watch?v=abc"), "whisper text")
        tr.assert_called_once_with("https://y/watch?v=abc")


if __name__ == "__main__":
    unittest.main()
