#!/usr/bin/env python3
"""HackDzatai — Stellar Evidence Agent.

Anchor an evidence bundle's SHA-256 hash on Stellar testnet and verify it
later against Horizon. The bundle itself never goes on-chain; only its hash
does (memo hash + manage-data entry), so anyone can check that a bundle
existed in exactly this form at anchor time without seeing its contents.
"""
import argparse, hashlib, json, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"
NETWORK_PASSPHRASE = "Test SDF Network ; September 2015"

def bundle_hash(bundle: dict) -> bytes:
    canonical = json.dumps(bundle, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).digest()

def load_bundle(path: str) -> dict:
    with open(path) as f:
        return json.load(f)

def anchor(bundle_path: str, secret: str) -> dict:
    from stellar_sdk import Keypair, Server, TransactionBuilder, HashMemo
    kp = Keypair.from_secret(secret)
    server = Server(HORIZON)
    account = server.load_account(kp.public_key)
    digest = bundle_hash(load_bundle(bundle_path))
    tx = (
        TransactionBuilder(account, NETWORK_PASSPHRASE, base_fee=100)
        .append_manage_data_op(data_name="evidence_sha256", data_value=digest)
        .add_memo(HashMemo(digest))
        .set_timeout(60)
        .build()
    )
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return {"tx_hash": resp["hash"], "ledger": resp["ledger"],
            "account": kp.public_key, "bundle_sha256": digest.hex()}

def verify(bundle_path: str, tx_hash: str) -> dict:
    digest = bundle_hash(load_bundle(bundle_path))
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}", timeout=20) as r:
        tx = json.load(r)
    memo = tx.get("memo", "")
    # Horizon returns hash memos base64-encoded
    import base64
    try:
        memo_bytes = base64.b64decode(memo)
    except Exception:
        memo_bytes = b""
    ok = tx.get("memo_type") == "hash" and memo_bytes == digest and tx.get("successful", False)
    return {"verified": ok, "tx_hash": tx_hash, "ledger": tx.get("ledger"),
            "created_at": tx.get("created_at"), "source_account": tx.get("source_account"),
            "bundle_sha256": digest.hex()}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("hash"); a.add_argument("bundle")
    a = sub.add_parser("anchor"); a.add_argument("bundle")
    a.add_argument("--secret-env", default="STELLAR_TESTNET_SECRET")
    v = sub.add_parser("verify"); v.add_argument("bundle"); v.add_argument("tx_hash")
    args = p.parse_args()
    if args.cmd == "hash":
        print(bundle_hash(load_bundle(args.bundle)).hex())
    elif args.cmd == "anchor":
        import os
        secret = os.environ.get(args.secret_env)
        if not secret:
            sys.exit(f"set {args.secret_env} to a Stellar TESTNET secret key")
        print(json.dumps(anchor(args.bundle, secret), indent=2))
    else:
        result = verify(args.bundle, args.tx_hash)
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["verified"] else 1)

if __name__ == "__main__":
    main()
