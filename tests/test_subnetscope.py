import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from subnetscope import gini, analyze

def test_gini_equal(): assert gini([1, 1, 1, 1]) == 0.0
def test_gini_concentrated(): assert gini([0, 0, 0, 100]) > 0.0
def test_gini_all_zero(): assert gini([0, 0, 0]) == 0.0

def test_analyze_flags():
    data = {"subnet": {"id": 99, "name": "Test", "price": 0.01}, "neurons": [
        {"is_validator": False, "emission": 100, "incentive": 1, "last_update": 10},
        # A miner that never set weights is normal and must not count as stale.
        {"is_validator": False, "emission": 0, "incentive": 0, "last_update": 999999},
        {"is_validator": True, "vtrust": 0.9, "last_update": 10},
        {"is_validator": True, "vtrust": 0.8, "last_update": 9000}]}
    r = analyze(data)
    assert r["health_score"] >= 0 and r["miners"] == 2
    assert r["stale_validators"] == 1, r

if __name__ == "__main__":
    test_gini_equal(); test_gini_concentrated(); test_gini_all_zero(); test_analyze_flags()
    print("4/4 tests pass")
