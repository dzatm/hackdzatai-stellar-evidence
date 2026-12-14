import json, os, tempfile
from evidence_agent import bundle_hash, load_bundle

def test_hash_is_deterministic_and_order_independent():
    a = {"x": 1, "y": [2, 3]}
    b = {"y": [2, 3], "x": 1}
    assert bundle_hash(a) == bundle_hash(b)
    assert len(bundle_hash(a)) == 32

def test_tamper_changes_hash():
    assert bundle_hash({"claim": "a"}) != bundle_hash({"claim": "b"})

def test_sample_bundle_loads():
    bundle = load_bundle(os.path.join(os.path.dirname(__file__), "sample_bundle.json"))
    assert bundle["agent"].startswith("HackDzatai")
