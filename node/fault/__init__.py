"""Oshada: fault tolerance."""


class Fault:
    def __init__(self, node):
        self.node = node

    async def send(self, target, message):
        """The only way to send a message to another node. Returns the reply."""
        raise NotImplementedError

    async def send_heartbeats(self) -> None:
        """Leader only: contact every follower each HEARTBEAT_MS."""
        raise NotImplementedError

    async def check_leader(self) -> None:
        """Start an election when the leader has been silent for too long."""
        raise NotImplementedError

    async def forward_to_leader(self, bid) -> str:
        """Pass a stamped bid to the current leader. Returns the bid result."""
        raise NotImplementedError

    def save(self, term, vote, entries) -> None:
        """Write to disk. Returns only when the data is safe."""
        raise NotImplementedError

    def load_after_restart(self) -> None:
        """Rebuild term, vote and log from disk."""
        raise NotImplementedError

    async def catch_up(self) -> None:
        """Move from CATCHING_UP to READY once the log is up to date."""
        raise NotImplementedError

    # Small helpers that other parts call

    def leader_contact(self) -> None:
        """Reset the leader timeout. Called after a valid message or a granted vote."""
        raise NotImplementedError
