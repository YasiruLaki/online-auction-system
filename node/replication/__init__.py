"""Thevinu: replication and consistency."""


class Replication:
    def __init__(self, node):
        self.node = node

    async def send_entries(self, follower) -> bool:
        """Leader only: send what the follower is missing, or an empty heartbeat."""
        raise NotImplementedError

    def progress(self, follower) -> int:
        """Highest log index known to be saved on this follower."""
        raise NotImplementedError

    def apply(self, entry) -> str:
        """Run one committed entry against the auction store. Returns the result."""
        raise NotImplementedError

    def already_done(self, request_id):
        """The original result for a repeated request, or None."""
        raise NotImplementedError

    def pick_winner(self, auction_id):
        """The winning bid, or None if there were no accepted bids."""
        raise NotImplementedError

    async def read_bids(self, auction_id, mode):
        """mode is "correct" or "fast"."""
        raise NotImplementedError

    # Small helpers that other parts call

    def reset_progress(self) -> None:
        """Start tracking followers again. Called by a new leader."""
        raise NotImplementedError
