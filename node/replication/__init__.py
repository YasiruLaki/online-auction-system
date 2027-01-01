"""Thevinu: replication and consistency."""
from node.state import ACCEPTED, CLOSED, TOO_LOW, Entry


class Replication:
    def __init__(self, node):
        self.node = node
        self.auctions = {}
        self.results = {}
        self.match = {}
        self.next = {}

    async def send_entries(self, follower) -> bool:
        """Leader only: send what the follower is missing, or an empty heartbeat."""
        raise NotImplementedError

    def progress(self, follower) -> int:
        """Highest log index known to be saved on this follower."""
        return self.match.get(follower, 0)

    def apply(self, entry) -> str:
        """Run one committed entry against the auction store. Returns the result."""
        if isinstance(entry, dict):
            entry = Entry(**entry)

        earlier = self.already_done(entry.request_id)
        if earlier is not None:
            return earlier

        if entry.type == "CREATE_AUCTION":
            result = self._create_auction(entry)
        elif entry.type == "PLACE_BID":
            result = self._place_bid(entry)
        elif entry.type == "CLOSE_AUCTION":
            result = self._close_auction(entry)
        elif entry.type == "NOOP":
            result = ACCEPTED
        else:
            raise ValueError(f"unknown entry type: {entry.type}")

        if entry.request_id:
            self.results[entry.request_id] = result
        return result

    def already_done(self, request_id):
        """The original result for a repeated request, or None."""
        if not request_id:
            return None
        return self.results.get(request_id)

    def pick_winner(self, auction_id):
        """The winning bid, or None if there were no accepted bids."""
        auction = self.auctions.get(auction_id)
        if auction is None:
            return None
        return auction["highest"]

    async def read_bids(self, auction_id, mode):
        """mode is "correct" or "fast"."""
        raise NotImplementedError

    # Small helpers that other parts call

    def reset_progress(self) -> None:
        """Start tracking followers again. Called by a new leader."""
        last_index = len(self.node.state.log)
        for follower in self.node.state.peers:
            self.match[follower] = 0
            self.next[follower] = last_index + 1

    def _create_auction(self, entry):
        if entry.auction_id not in self.auctions:
            self.auctions[entry.auction_id] = {
                "item": entry.item,
                "starting_price": entry.starting_price,
                "min_increment": entry.min_increment,
                "closes_at_ms": entry.closes_at_ms,
                "closed": False,
                "highest": None,
                "winner": None,
            }
        return ACCEPTED

    def _place_bid(self, entry):
        auction = self.auctions.get(entry.auction_id)
        if (auction is None
                or auction["closed"]
                or entry.received_at_ms >= auction["closes_at_ms"]):
            return CLOSED

        highest = auction["highest"]
        if highest is None:
            minimum = auction["starting_price"]
        else:
            minimum = highest["amount"] + auction["min_increment"]
        if entry.amount < minimum:
            return TOO_LOW

        auction["highest"] = {
            "request_id": entry.request_id,
            "bidder": entry.bidder,
            "amount": entry.amount,
            "index": entry.index,
        }
        return ACCEPTED

    def _close_auction(self, entry):
        auction = self.auctions.get(entry.auction_id)
        if auction is not None and not auction["closed"]:
            auction["closed"] = True
            auction["winner"] = self.pick_winner(entry.auction_id)
        return ACCEPTED