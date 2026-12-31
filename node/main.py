import os
import time

from node.consensus import Consensus
from node.fault import Fault
from node.ordering import Ordering
from node.replication import Replication
from node.state import State


class Node:
    """Joins the four parts. Each part reaches the others through self.node."""

    def __init__(self, node_id, peers):
        self.state = State(node_id=node_id, peers=peers)
        self.ordering = Ordering(self)
        self.consensus = Consensus(self)
        self.fault = Fault(self)
        self.replication = Replication(self)


def main():
    node_id = os.environ["NODE_ID"]
    peers = {}
    for address in os.environ["PEERS"].split(","):
        name = address.split(":")[0]
        if name != node_id:
            peers[name] = address
    Node(node_id, peers)
    print(f"{node_id} started, peers: {', '.join(peers)}", flush=True)
    # Replace this loop with the gRPC server and the background tasks.
    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
