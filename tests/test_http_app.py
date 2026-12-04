import unittest

from src.http_app import response_for


class HttpTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(response_for("/health"), (200, {"status": "ok"}))

    def test_add(self):
        self.assertEqual(response_for("/add?a=2&b=3"), (200, {"result": 5}))

    def test_invalid_number(self):
        self.assertEqual(response_for("/add?a=x&b=3")[0], 400)
