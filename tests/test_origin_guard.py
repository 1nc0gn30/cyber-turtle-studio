import unittest
import cyber_turtle_studio.ui_server as ui_server


class TestOriginGuard(unittest.TestCase):
    def test_exact_port_local_origins_allowed(self):
        for o in (
            None,
            "",
            "http://127.0.0.1:8129",
            "http://localhost:8129",
            "http://[::1]:8129",
            "http://127.0.0.1:3000",
            "http://localhost:3000",
            "https://localhost:3000",
        ):
            self.assertTrue(ui_server._is_local_origin(o, server_port=8129), o)

    def test_port_suffix_and_foreign_origins_blocked(self):
        for o in (
            "https://evil.example.invalid",
            "http://localhost.evil.example",
            "http://127.0.0.1:81290",
            "http://localhost:8080",
            "http://127.0.0.1:9000",
            "https://localhost",
            "null",
            "file://",
            "http://192.168.1.5:8129",
        ):
            self.assertFalse(ui_server._is_local_origin(o, server_port=8129), o)

    def test_loopback_host_guard(self):
        for h in (None, "", "127.0.0.1:8129", "localhost:8129", "[::1]:8129", "127.0.0.1", "localhost"):
            self.assertTrue(ui_server._is_loopback_host(h, server_port=8129), h)
        for h in ("evil.example.invalid", "evil.example.invalid:8129", "127.0.0.1:9999", "192.168.1.10:8129"):
            self.assertFalse(ui_server._is_loopback_host(h, server_port=8129), h)


if __name__ == "__main__":
    unittest.main()
