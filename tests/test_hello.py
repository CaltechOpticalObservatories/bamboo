"""HELLO handling."""
from __future__ import annotations

import unittest

from bamboo import MessageBuilder, Protocol, pack_frame

from test_pack_frames import LocalTransport


class HelloTests(unittest.TestCase):
    """A HELLO teaches the receiver the sender's keys."""

    def test_hello_learns_keys(self) -> None:
        """Learn the keys a peer announces."""
        peers: dict = {}
        receiver = Protocol(LocalTransport(peers, "receiver", True), "receiver")
        hello = MessageBuilder("sender").hello(caps=[], keys=["k"], subs=[], rev=1, ts=1.0).to(None).build()
        LocalTransport(peers, "sender", True).send("broadcast:*", pack_frame(hello))
        self.assertTrue(receiver.keys.peer_supports("sender", "k"))

    def test_announce_hello(self) -> None:
        """Announce this peer's keys to the others."""
        peers: dict = {}
        sender = Protocol(LocalTransport(peers, "sender", True), "sender")
        receiver = Protocol(LocalTransport(peers, "receiver", True), "receiver")
        sender.serve("k", lambda _payload, _ctx: {"ok": True})
        sender.announce_hello()
        self.assertTrue(receiver.keys.peer_supports("sender", "k"))


if __name__ == "__main__":
    unittest.main()
