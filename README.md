# Drydown

[Open Drydown](https://gqzy999.github.io/drydown-genlayer/) · [Intelligent Contract](contracts/main.py) · [Transaction evidence](evidence.json)

A buyer requests a sample with a particular opening, heart and base. Sellers often describe the same notes differently. A low price should never beat a banned note. The buyer can decide when bidding ends but cannot edit eligibility or select a more expensive winner.

## Run a request

1. Call `request(number, brief, ceiling)` with all three phases, exclusions and a cap in integer US cents (1–100000). Share the URL with sellers.
2. Each outside wallet can submit one `quote(key, revision, description, price)`. The book takes up to 12 offers, including excluded ones. A stale revision means another quote arrived first. Reload and review before signing again.
3. Validators compare each phase in context and check exclusions across all phases. A rose opening cannot fill a missing rose heart. All three matches and a clear exclusion check are required. The contract sorts qualifying indexes by price then arrival.
4. The buyer calls `close(key, revision)`. The first qualifying index wins or the request ends UNFILLED. Only the selected seller can call `confirm(key, revision)`.

Without consensus a buyer-controlled matching service could quietly reorder eligibility. This public RFQ records descriptive fit and a seller acknowledgement. It does not test the actual scent, prevent multiple wallets, enforce a closing deadline, settle funds or handle shipping.

## Consensus boundary

Validators independently interpret untrusted text inside `gl.eq_principle.strict_eq`. Each execution normalizes case and field ordering and retries malformed output once. All required semantic labels must agree under the equivalence check. Missing or unsupported labels after retry abort the write. Deterministic code applies the state transition. Models can still make mistakes or follow malicious text. Keep sensitive information off chain.

## Inspect or reproduce

- GenLayer Studionet contract `0xf8B9c5B8687A00dAdd28b205949F07b5A453D565`
- Deployment `0x192ace8a6b28dfc2dbb4647c6bf6d726a56aeb8aa5389df27f587ebc74542fd9`
- Example key `0xc17ffc091ab1cc4b281a28fdff3e9ec4e8e37f1b/1`

Call `inspect_record(key)` for JSON. An unknown key returns an empty object. Deploy the Python file unchanged with no constructor arguments in GenLayer Studio. Follow the positional arguments and signer roles in evidence.json with fresh addresses. Use the lowercase creator address followed by a slash and an unused number from 1 to 9999. Replace nominated addresses too. Read the current `rev` before each update. It starts at zero. The example uses synthetic inputs and real network transactions. Accepted state can change before finality.

Run `python -m unittest -v` with Python 3.11+ for offline checks. These exercise the source with a simulated host and fixed semantic responses. Live agreement is tested separately on Studionet.

## Local application

With Node 22+, npm and Python 3, run `npm ci` then `npm start`. Visit http://127.0.0.1:4270. Read the example without signing. Use an injected EIP-1193 wallet for writes and review network and fees. The client stores a pending transaction hash and record key locally. Reload to resume polling after an interruption. Verify the receipt before resubmitting. The public deployment serves only the static files from the gh-pages branch.

### Recorded run

The $10 vanilla offer failed the exclusion check. The $22 and $18 offers qualified. The contract chose the $18 seller, who confirmed the order.

The replay test checks the source digest, injects the recorded semantic findings, runs every method as its recorded sender and compares each intermediate state. It does not independently verify signatures or model output. The vote counts are snapshots from transaction receipts. Use the hashes to inspect the network independently.
