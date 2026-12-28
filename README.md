# Drydown

[Open Drydown](https://gqzy999.github.io/drydown-genlayer/) · [Contract](contracts/main.py) · [Evidence](evidence.json) · [Tests](test_rules.py)

Drydown is a sample procurement market with independent inspection. Validators assess three scent stages and exclusions twice, first on seller listings and then on examiner observations. A failed sample removes the cheapest candidate and automatically advances the next offer.

## Run a sample request

1. Call `request(number, brief, ceiling, examiner)`. State opening, heart, base and exclusions. Set the cap in US cents (1–100000). Nominate an examiner distinct from the buyer. Neither can bid.
2. Share the link with sellers. Each outside address can call `quote(key, revision, description, price)` once. Twelve offers maximum. The contract ranks qualifying offers by price and then arrival.
3. Buyer calls `close(key, revision)` to freeze bids. No award occurs at close. If an offer qualifies, the lowest one enters INSPECTION.
4. Only the examiner can call `inspect_sample(key, revision, observation)` for the current head. Describe all three phases. The listing cannot supply missing observations. A failed sample is excluded and the next candidate advances without buyer intervention. An empty queue ends UNFILLED.
5. A passing observation fixes the winner. Only that seller can call `confirm(key, revision)`.

### Why distributed interpretation matters

A reviewer signs sensory evidence and never submits a pass/fail flag. Validators compare stage-specific language and distinguish a prohibited note from its explicit denial. Literal and analogous descriptions count as matches. Missing and misplaced notes both fail the affected stage. The exclusion veto remains independent. Inspect `offers` for original fit, `reviews` for observed fit and `order` for surviving indexes.

The contract cannot smell the sample, prove examiner independence beyond wallet separation, prevent collusion, or force inspection. Quotes are nonbinding. No shipment, payments or physical certification are provided.

## Recorded run

Both sellers originally qualified. The examiner reported vanilla in the $10 sample despite the listing's denial. Validators vetoed it. The $22 sample passed all three stage checks and the exclusion check. Its seller confirmed the award.

- Studionet contract `0xc60225a3634Cb5b4a4B1978831D7e97370b9e9AF`
- Deployment `0x59fd3c7b7a1e31b1d9690b504ea0da3c849b85a9d9981e3e88b4ecb55425a75a`
- Record `0xc6ef07194a67eba7753f3f046eb6c01839eccd22/1`
- [Previous deployment and evidence](https://github.com/gqzy999/drydown-genlayer/tree/530559bb5d5a43e4fec8a9566a09f348f22a5dda)

This is a fresh deployment. Old keys remain on the previous address. No records were migrated. All examples use synthetic evidence and actual Studionet transactions.

## Verify or integrate

Deploy the Python source without constructor arguments in GenLayer Studio. Choose an unused number from 1 to 9999. Keys are the lowercase creator address, slash and number. Read `inspect_record(key)` for JSON. A missing record returns an empty object. Read `rev` before every update. It starts at zero. To replay, follow the method order and roles in evidence.json, substituting your own wallets and key.

Run `python -m unittest -v` with Python 3.11+. Offline tests use a host double. The replay checks the source digest and recomputes each transition from the recorded findings. It does not reproduce model inference or verify signatures. Use the transaction hashes to check the network independently. Vote counts are receipt snapshots. Accepted state may change before finality.

Each node normalizes a closed vocabulary to business effects before `gl.eq_principle.strict_eq`. Different raw labels can agree when the resulting effects match. Incomplete outputs retry once and then fail closed. This cannot guarantee correct interpretation. Avoid private data and adversarial prompts.

## Run the client

With Node 22+, npm and Python 3, run `npm ci` and `npm start`. Open http://127.0.0.1:4270. Read without signing or connect an injected EIP-1193 wallet to write. Check the network and fees. The browser saves the pending hash and record key for receipt recovery after a reload. Refresh before retrying stale transactions. Only the static client is published on gh-pages.
