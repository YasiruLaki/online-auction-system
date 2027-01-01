"""Thevinu: replication tests."""
import unittest

from node.main import Node
from node.state import ACCEPTED, CLOSED, TOO_LOW, Entry

CLOSE_AT = 1_000_000


def create(index=1, auction_id="A1", start=1000, increment=100):
    return Entry(type="CREATE_AUCTION", index=index, term=1,
                 request_id=f"create-{auction_id}", auction_id=auction_id,
                 item="Guitar", starting_price=start, min_increment=increment,
                 closes_at_ms=CLOSE_AT)


def bid(index, request_id, bidder, amount, at=500_000, auction_id="A1"):
    return Entry(type="PLACE_BID", index=index, term=1, request_id=request_id,
                 auction_id=auction_id, bidder=bidder, amount=amount,
                 received_at_ms=at, lamport=index, received_by="node1")


def close(index, auction_id="A1", request_id=None):
    return Entry(type="CLOSE_AUCTION", index=index, term=1,
                 request_id=request_id or f"close-{auction_id}-{index}",
                 auction_id=auction_id)


def noop(index):
    return Entry(type="NOOP", index=index, term=2)


def new_replication():
    node = Node("node1", {"node2": "node2:50051", "node3": "node3:50051",
                          "node4": "node4:50051", "node5": "node5:50051"})
    return node.replication


class TestFirstBid(unittest.TestCase):
    def setUp(self):
        self.r = new_replication()
        self.r.apply(create())

    def test_below_starting_price(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 999)), TOO_LOW)

    def test_at_starting_price(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 1000)), ACCEPTED)

    def test_above_starting_price(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 1500)), ACCEPTED)


class TestIncrement(unittest.TestCase):
    def setUp(self):
        self.r = new_replication()
        self.r.apply(create())
        self.r.apply(bid(2, "a-1", "alice", 1000))

    def test_exactly_the_increment(self):
        self.assertEqual(self.r.apply(bid(3, "b-1", "bob", 1100)), ACCEPTED)

    def test_just_below_the_increment(self):
        self.assertEqual(self.r.apply(bid(3, "b-1", "bob", 1099)), TOO_LOW)

    def test_equal_bid_later_loses(self):
        self.assertEqual(self.r.apply(bid(3, "b-1", "bob", 1000)), TOO_LOW)


class TestClosing(unittest.TestCase):
    def setUp(self):
        self.r = new_replication()
        self.r.apply(create())

    def test_bid_exactly_at_closing_time_is_closed(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 1000, at=CLOSE_AT)), CLOSED)

    def test_bid_one_ms_before_closing_is_fine(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 1000, at=CLOSE_AT - 1)), ACCEPTED)

    def test_bid_after_close_entry_is_closed(self):
        self.r.apply(close(2))
        self.assertEqual(self.r.apply(bid(3, "a-1", "alice", 5000, at=1)), CLOSED)

    def test_unknown_auction_is_closed(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 1000, auction_id="ZZ")), CLOSED)

    def test_winner_is_highest_accepted_bid(self):
        self.r.apply(bid(2, "a-1", "alice", 1000))
        self.r.apply(bid(3, "b-1", "bob", 1500))
        self.r.apply(bid(4, "a-2", "alice", 1550))
        self.r.apply(close(5))
        winner = self.r.pick_winner("A1")
        self.assertEqual((winner["bidder"], winner["amount"]), ("bob", 1500))

    def test_no_bids_means_no_winner(self):
        self.r.apply(close(2))
        self.assertIsNone(self.r.pick_winner("A1"))

    def test_second_close_changes_nothing(self):
        self.r.apply(bid(2, "a-1", "alice", 1000))
        self.r.apply(close(3, request_id="close-by-leader-1"))
        self.r.apply(close(4, request_id="close-by-leader-2"))
        self.assertEqual(self.r.pick_winner("A1")["bidder"], "alice")


class TestRetries(unittest.TestCase):
    def setUp(self):
        self.r = new_replication()
        self.r.apply(create())

    def test_same_request_twice_same_answer_one_bid(self):
        first = self.r.apply(bid(2, "alice-17", "alice", 1000))
        again = self.r.apply(bid(3, "alice-17", "alice", 1000))
        self.assertEqual(first, again)

        self.assertEqual(self.r.apply(bid(4, "b-1", "bob", 1100)), ACCEPTED)

    def test_rejected_retry_stays_rejected(self):
        self.assertEqual(self.r.apply(bid(2, "a-1", "alice", 10)), TOO_LOW)
        self.assertEqual(self.r.apply(bid(3, "a-1", "alice", 10)), TOO_LOW)

    def test_already_done(self):
        self.assertIsNone(self.r.already_done("alice-17"))
        self.r.apply(bid(2, "alice-17", "alice", 1000))
        self.assertEqual(self.r.already_done("alice-17"), ACCEPTED)

    def test_noop_has_no_request_id(self):
        self.assertEqual(self.r.apply(noop(2)), ACCEPTED)
        self.assertIsNone(self.r.already_done(""))

    def test_plain_dict_entry_works_too(self):
        entry = {"type": "PLACE_BID", "index": 2, "request_id": "d-1",
                 "auction_id": "A1", "bidder": "dan", "amount": 1000,
                 "received_at_ms": 10}
        self.assertEqual(self.r.apply(entry), ACCEPTED)


class TestAllNodesAgree(unittest.TestCase):
    def test_two_nodes_given_same_entries_end_up_identical(self):
        entries = [
            create(1),
            bid(2, "a-1", "alice", 1000),
            bid(3, "b-1", "bob", 1000),
            bid(4, "b-2", "bob", 1200),
            bid(5, "a-1", "alice", 1000),
            noop(6),
            bid(7, "c-1", "carol", 9999, at=CLOSE_AT + 5),
            close(8),
        ]
        one, two = new_replication(), new_replication()
        results_one = [one.apply(e) for e in entries]
        results_two = [two.apply(e) for e in entries]

        self.assertEqual(results_one, results_two)
        self.assertEqual(one.auctions, two.auctions)
        self.assertEqual(one.results, two.results)
        self.assertEqual(one.pick_winner("A1")["bidder"], "bob")


class TestProgress(unittest.TestCase):
    def setUp(self):
        self.r = new_replication()
        self.r.node.state.log = [noop(i) for i in range(1, 6)]

    def test_unknown_follower_is_zero(self):
        self.assertEqual(self.r.progress("node2"), 0)

    def test_reset_progress(self):
        self.r.reset_progress()
        for follower in ["node2", "node3", "node4", "node5"]:
            self.assertEqual(self.r.progress(follower), 0)
            self.assertEqual(self.r.next[follower], 6)

    def test_reset_after_progress_starts_again(self):
        self.r.reset_progress()
        self.r.match["node2"] = 5
        self.assertEqual(self.r.progress("node2"), 5)
        self.r.reset_progress()
        self.assertEqual(self.r.progress("node2"), 0)


if __name__ == "__main__":
    unittest.main()
