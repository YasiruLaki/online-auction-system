"""Shared data types. Change these only after telling the whole group."""
from dataclasses import dataclass, field

# Shared numbers (milliseconds)
HEARTBEAT_MS = 100
ELECTION_TIMEOUT_MS = (500, 1000)
SYNC_EVERY_MS = 1000
HOLD_MS = 200
MAX_STAMP_ERROR_MS = 500
CLOSE_GRACE_MS = 300
MAJORITY = 3

# Bid results
ACCEPTED = "ACCEPTED"
TOO_LOW = "TOO_LOW"
CLOSED = "CLOSED"
UNAVAILABLE = "UNAVAILABLE"


@dataclass
class Bid:
    request_id: str
    auction_id: str
    bidder: str
    amount: int
    received_at_ms: int = 0
    lamport: int = 0
    received_by: str = ""


@dataclass
class Entry:
    type: str  # CREATE_AUCTION, PLACE_BID, CLOSE_AUCTION or NOOP
    index: int = 0
    term: int = 0
    request_id: str = ""
    auction_id: str = ""
    # PLACE_BID
    bidder: str = ""
    amount: int = 0
    received_at_ms: int = 0
    lamport: int = 0
    received_by: str = ""
    # CREATE_AUCTION
    item: str = ""
    starting_price: int = 0
    min_increment: int = 0
    closes_at_ms: int = 0


@dataclass
class State:
    node_id: str
    peers: dict  # other nodes: name -> address
    role: str = "FOLLOWER"  # FOLLOWER, CANDIDATE or LEADER
    status: str = "READY"  # CATCHING_UP or READY
    term: int = 0
    voted_for: str = ""
    leader_id: str = ""
    log: list = field(default_factory=list)  # log[0] is the entry with index 1
    commit_index: int = 0
    last_applied: int = 0
