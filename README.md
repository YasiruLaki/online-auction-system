# Online Auction System

A fault-tolerant auction that runs on five nodes (SCS2314 group assignment).

## Requirements

- Git
- Docker with Docker Compose

## Run it

    docker compose up --build -d
    docker compose ps
    docker compose logs -f

Stop it: `docker compose down`. To delete the saved data as well, add `-v`.

## Run the tests

    docker compose run --rm --build node1 python -m unittest discover -s tests -t .

## Fault tests

Add one command per test here.

## Who built what

| Part | Folder | Member |
|---|---|---|
| Time and ordering | `node/ordering`, `client` | Sandamina |
| Consensus | `node/consensus`, `proto` | Yasiru |
| Fault tolerance | `node/fault`, Docker files | Oshada |
| Replication and consistency | `node/replication`, checker in `scripts` | Thevinu |
