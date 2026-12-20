# SubnetScope — Bittensor Subnet Health Analyzer
**2026 Bittensor Global Hackathon · Track 2: Tools and Infrastructure**

Subnet explorers show price and emissions. They don't answer the question a miner,
validator, or staker actually asks before committing capital: *is this subnet healthy,
or is emission captured by a handful of neurons while most slots sit idle?*

SubnetScope pulls the live metagraph for any subnet (Taoswap free public API, no key)
and computes, in one command:
- **Emission concentration** — Gini coefficient + top-10 miner emission share
- **Miner activity** — share of miners actually earning incentive
- **Validator trust** — average vtrust across the validator set
- **Validator staleness** — validators that haven't set weights in >5,000 blocks
  (miners are not expected to set weights, so they are excluded)
- **Health score (0–100)** — weighted composite, with explicit red-flag warnings

## Quickstart
```bash
python3 subnetscope.py 1 64 8 19        # compare subnets
python3 subnetscope.py 64 --json        # machine-readable output
PYTHONPATH=. python3 tests/test_subnetscope.py
```
Zero dependencies (Python 3 stdlib only).

## Live findings (2026-12-20, real metagraph data)
| Subnet | Health | Active miners | Emission Gini | Top-10 share |
|---|---|---|---|---|
| SN1 Apex | 28.8 | 4/246 (2%) | 0.990 | 100% |
| SN64 Chutes | 35.7 | 14/242 (6%) | 0.961 | 90% |
| SN8 Vanta | 34.9 | 18/243 (7%) | 0.995 | 100% |
| SN19 blockmachine | 28.3 | 28/244 (12%) | 0.967 | 90% |

Emission capture is the norm, not the exception — exactly why a health lens matters
before staking or registering. Scores are relative diagnostics, not financial advice.

## Roadmap to final (2027-01-19)
- Historical health trends (snapshot diffing, deregistration-risk alerts)
- Weight-copying / collusion similarity detection between validators
- Web dashboard + alert webhooks for subnet owners

Built during the hackathon by Meibo Li (automation engineering, North China Electric
Power University) with AI-agent assistance, disclosed honestly.
