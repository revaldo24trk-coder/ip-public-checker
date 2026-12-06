import unittest
from unittest.mock import patch
from app import app, check_one_ip, lookup_public_ip_details


class IPCheckerTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"IP Public Checker", response.data)
        self.assertIn(b"IP Address Lookup", response.data)

    @patch("app.fetch_public_ip", return_value="203.0.113.8")
    def test_ipv4_result_available(self, mocked_fetch):
        result = check_one_ip("https://example.test", 4)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["address"], "203.0.113.8")

    @patch("app.fetch_public_ip", return_value="2001:db8::8")
    def test_ipv6_result_available(self, mocked_fetch):
        result = check_one_ip("https://example.test", 6)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["address"], "2001:db8::8")

    @patch("app.fetch_public_ip", side_effect=TimeoutError("timeout"))
    def test_api_error_is_handled(self, mocked_fetch):
        result = check_one_ip("https://example.test", 4)
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["address"])

    @patch("app.urlopen")
    def test_lookup_endpoint_returns_normalized_details(self, mocked_urlopen):
        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return (
                    b'{"success":true,"ip":"8.8.8.8","type":"IPv4",'
                    b'"country":"United States","region":"California",'
                    b'"city":"Mountain View","connection":{"asn":15169,'
                    b'"isp":"Google LLC","org":"Google LLC"}}'
                )

        mocked_urlopen.return_value = FakeResponse()
        response = self.client.post("/api/lookup-ip", json={"ip": "8.8.8.8"})
        self.assertEqual(response.status_code, 200)
        result = response.get_json()["result"]
        self.assertEqual(result["country"], "United States")
        self.assertEqual(result["city"], "Mountain View")
        self.assertEqual(result["asn"], "AS15169")
        self.assertEqual(result["version"], "IPv4")

    def test_lookup_rejects_invalid_ip(self):
        response = self.client.post("/api/lookup-ip", json={"ip": "not-an-ip"})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])

    def test_lookup_rejects_private_ip(self):
        response = self.client.post("/api/lookup-ip", json={"ip": "192.168.1.1"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("IP publik", response.get_json()["message"])

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
