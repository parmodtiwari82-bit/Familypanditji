import json
import unittest
from unittest.mock import patch

from scripts.ollama_local_check import _local_origin, check_ollama


class OllamaLocalCheckTests(unittest.TestCase):
    def test_only_loopback_http_urls_are_accepted(self):
        self.assertEqual(_local_origin("http://127.0.0.1:11434/v1"), "http://127.0.0.1:11434")
        for url in (
            "https://127.0.0.1:11434/v1",
            "http://ollama.example/v1",
            "http://localhost.attacker.example/v1",
            "http://user:pass@localhost:11434/v1",
            "http://localhost:11434/other",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                _local_origin(url)

    @patch("scripts.ollama_local_check.urlopen")
    def test_installed_model_completes_without_authorization_header(self, mocked_urlopen):
        class Response:
            def __init__(self, payload):
                self.payload = payload
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps(self.payload).encode()

        mocked_urlopen.side_effect = [
            Response({"models": [{"name": "qwen2.5:7b"}]}),
            Response({"choices": [{"message": {"content": "OK"}}]}),
        ]
        ok, message = check_ollama("http://127.0.0.1:11434/v1", "qwen2.5:7b")
        self.assertTrue(ok, message)
        request = mocked_urlopen.call_args_list[1].args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/v1/chat/completions")
        self.assertIsNone(request.get_header("Authorization"))

    @patch("scripts.ollama_local_check.urlopen")
    def test_missing_model_is_reported_without_chat_request(self, mocked_urlopen):
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return b'{"models": [{"name": "other:latest"}]}'
        mocked_urlopen.return_value = Response()
        ok, message = check_ollama("http://localhost:11434/v1", "missing:latest")
        self.assertFalse(ok)
        self.assertIn("not installed", message)
        self.assertEqual(mocked_urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
