"""Sandamina: time and ordering."""


class Ordering:
    def __init__(self, node):
        self.node = node

    def now(self) -> int:
        """Synchronised time in milliseconds."""
        raise NotImplementedError

    async def sync_clocks(self) -> bool:
        """Leader only: one sync round. True if a majority took part."""
        raise NotImplementedError

    def stamp_bid(self, bid):
        """Fill in received_at_ms, lamport and received_by. Returns the bid."""
        raise NotImplementedError

    def check_timestamp(self, bid):
        """Leader only: replace a timestamp that is too far off. Returns the bid."""
        raise NotImplementedError

    async def submit_bid(self, bid) -> str:
        """Leader only: hold, sort and propose. Returns the bid result."""
        raise NotImplementedError

    async def close_due_auctions(self) -> None:
        """Leader only: propose CLOSE_AUCTION for every overdue auction."""
        raise NotImplementedError

    # Small helpers that other parts call

    def tick(self) -> int:
        """Add 1 to the Lamport counter and return it. Called before sending."""
        raise NotImplementedError

    def observe(self, lamport) -> None:
        """Update the counter from a received message."""
        raise NotImplementedError

    def adjust_clock(self, change_ms) -> None:
        """Move this node's synchronised time by change_ms."""
        raise NotImplementedError

    def set_skew(self, skew_ms) -> None:
        """Testing only: pretend this node's clock is wrong."""
        raise NotImplementedError
