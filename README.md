# HackDzatai — Stellar Evidence Agent

Anchor an evidence bundle's SHA-256 hash on Stellar testnet, then verify it
against Horizon. The bundle stays off-chain; only its hash is published
(memo hash + `evidence_sha256` manage-data entry), so anyone can prove a
bundle existed in exactly this form at anchor time without seeing its contents.

Built during Stellar Hacks: Full Orbit (Dec 2026) by HackDzatai — angga
Ramadan working with AI agents. **AI disclosure:** code and docs were written
with AI assistance and reviewed/tested by the team; all on-chain actions are
testnet only.

## Live testnet proof
- Account: `GAQNC7EADSL3CJ3ZDFQ5TJMMOPWMCQYCXB7EM6EUCQGIVZ4A24IWYMLK`
- Anchor tx: `10f1529468c011665d6c079b7b8db75a20660ddd273afa509ec3e672414ac306`
  (ledger 6248425, 2026-12-14T16:29:38Z)
- Bundle SHA-256: `8efe0faaa02882991fffc3f1c8ca0d41107fde6e597b8fd89c06d55954e1a5c6`
- Explorer: https://stellar.expert/explorer/testnet/tx/10f1529468c011665d6c079b7b8db75a20660ddd273afa509ec3e672414ac306

## How to run
```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk pytest
.venv/bin/python -m pytest -q
# verify the anchored sample bundle (no keys needed)
.venv/bin/python evidence_agent.py verify sample_bundle.json 10f1529468c011665d6c079b7b8db75a20660ddd273afa509ec3e672414ac306
# hash your own bundle
.venv/bin/python evidence_agent.py hash sample_bundle.json
# anchor your own bundle (testnet secret via env, never commit it)
STELLAR_TESTNET_SECRET=S... .venv/bin/python evidence_agent.py anchor sample_bundle.json
```
Get a free testnet account from Friendbot: https://friendbot.stellar.org

## Honest scope
Working: canonical-JSON hashing, testnet anchoring, Horizon verification,
tamper detection (any bundle change fails verification). Not included:
mainnet support, bundle storage/hosting, multi-signer attestation.
License: MIT.
