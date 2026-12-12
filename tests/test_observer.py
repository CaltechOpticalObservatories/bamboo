"""Protocol events reported to an observer."""
from __future__ import annotations

import unittest
from typing import List

from bamboo import Protocol

from test_pack_frames import LocalTransport


def _pair() -> tuple[Protocol, Protocol]:
    peers: dict = {}
    server = Protocol(LocalTransport(peers, "server", True), "server")
    client = Protocol(LocalTransport(peers, "client", True), "client")
    server.serve("echo", lambda payload, _ctx: {"ok": True, "echo": payload})
    return server, client


class ObserverTests(unittest.TestCase):
    """``Protocol.observer`` sees every frame, handler run and request outcome."""

    def setUp(self) -> None:
        self.events: List[dict] = []
        self.server, self.client = _pair()
        self.server.observer = self.events.append
        self.client.observer = self.events.append

    def summary(self) -> List[tuple]:
        return [(e["peer"], e["event"], e.get("type"), e.get("status")) for e in self.events]

    def test_answered_request(self) -> None:
        """Report each frame of a REQ/ACK/RESP exchange, the handler, and the answer."""
        self.client.request_peer("server", "echo", {"x": 1}, timeout_s=1.0)
        self.assertEqual(self.summary(), [
            ("client", "send", "REQ", None),
            ("server", "recv", "REQ", None),
            ("server", "send", "ACK", None),
            ("client", "recv", "ACK", None),
            ("server", "handler_start", "REQ", None),
            ("server", "handler_end", "REQ", None),
            ("server", "send", "RESP", None),
            ("client", "recv", "RESP", None),
            ("client", "acked", "REQ", None),
            ("client", "result", "REQ", "answered"),
        ])
        self.assertEqual(len({e["transid"] for e in self.events}), 1)

    def test_timeout(self) -> None:
        """Report a timeout when the peer drops a REQ for a key it does not serve."""
        result = self.client.request_peer("server", "missing", {}, timeout_s=0.05)
        self.assertEqual(result["status"], "timeout")
        self.assertEqual(self.summary()[-1], ("client", "result", "REQ", "timeout"))

    def test_no_observer(self) -> None:
        """Run unobserved by default."""
        self.assertIsNone(Protocol(LocalTransport({}, "solo", True), "solo").observer)


if __name__ == "__main__":
    unittest.main()
