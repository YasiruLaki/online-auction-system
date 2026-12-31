"""Fails if anyone renames a shared function or changes its inputs."""
import inspect
import unittest

from node.main import Node

EXPECTED = {
    "ordering": {
        "now": [], "sync_clocks": [], "stamp_bid": ["bid"],
        "check_timestamp": ["bid"], "submit_bid": ["bid"], "close_due_auctions": [],
        "tick": [], "observe": ["lamport"], "adjust_clock": ["change_ms"],
        "set_skew": ["skew_ms"],
    },
    "consensus": {
        "start_election": [], "handle_vote_request": ["request"], "become_leader": [],
        "propose": ["entry"], "handle_append_entries": ["request"], "advance_commit": [],
        "step_down": ["term"],
    },
    "fault": {
        "send": ["target", "message"], "send_heartbeats": [], "check_leader": [],
        "forward_to_leader": ["bid"], "save": ["term", "vote", "entries"],
        "load_after_restart": [], "catch_up": [], "leader_contact": [],
    },
    "replication": {
        "send_entries": ["follower"], "progress": ["follower"], "apply": ["entry"],
        "already_done": ["request_id"], "pick_winner": ["auction_id"],
        "read_bids": ["auction_id", "mode"], "reset_progress": [],
    },
}
ASYNC = {
    "sync_clocks", "submit_bid", "close_due_auctions", "start_election", "become_leader",
    "propose", "send", "send_heartbeats", "check_leader", "forward_to_leader", "catch_up",
    "send_entries", "read_bids",
}


class InterfaceTest(unittest.TestCase):
    def test_shared_functions(self):
        node = Node("node1", {"node2": "node2:50051"})
        for part, functions in EXPECTED.items():
            for name, inputs in functions.items():
                with self.subTest(function=f"{part}.{name}"):
                    function = getattr(getattr(node, part), name)
                    self.assertEqual(list(inspect.signature(function).parameters), inputs)
                    self.assertEqual(inspect.iscoroutinefunction(function), name in ASYNC)


if __name__ == "__main__":
    unittest.main()
