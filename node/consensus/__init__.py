"""Yasiru: consensus."""


class Consensus:
    def __init__(self, node):
        self.node = node

    async def start_election(self) -> None:
        """Start a new term and ask the other nodes for votes."""
        raise NotImplementedError

    def handle_vote_request(self, request):
        """Decide whether to vote for the sender. Returns the reply."""
        raise NotImplementedError

    async def become_leader(self) -> None:
        """Take over as leader and commit a NOOP entry."""
        raise NotImplementedError

    async def propose(self, entry) -> str:
        """Leader only: append, replicate, wait for the commit. Returns the result."""
        raise NotImplementedError

    def handle_append_entries(self, request):
        """Follower: check, repair and extend the log. Returns the reply."""
        raise NotImplementedError

    def advance_commit(self) -> None:
        """Leader only: move commit_index forward and apply new entries."""
        raise NotImplementedError

    # Small helpers that other parts call

    def step_down(self, term) -> None:
        """Become a follower. Called when anyone sees a newer term."""
        raise NotImplementedError
