#!/usr/bin/env python3
"""SubnetScope — Bittensor subnet health analyzer (Track 2: Tools & Infrastructure).
Live data via Taoswap free public API (no key). Offline sample for tests/demo."""
import argparse, json, math, sys, urllib.request

API="https://api.taoswap.org"

def fetch(netuid, timeout=20):
    req=urllib.request.Request(f"{API}/metagraph/{netuid}/", headers={"User-Agent":"SubnetScope/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def gini(vals):
    v=sorted(vals)
    if not v: return 0.0
    n=len(v); s=sum(v)
    if s<=0: return 0.0
    return round((2*sum((i+1)*x for i,x in enumerate(v)))/(n*s)-(n+1)/n,4)

def blocks_since_update(n):
    # Taoswap exposes last_update = blocks since the neuron last set weights.
    if n.get("last_update") is not None: return n["last_update"]
    return (n.get("updated_at_block",0) or 0)-(n.get("last_update_block",0) or 0)

def analyze(data):
    neurons=data.get("neurons",[])
    subnet=data.get("subnet",{})
    miners=[n for n in neurons if not n.get("is_validator")]
    vals=[n for n in neurons if n.get("is_validator")]
    emissions=[n.get("emission",0) or 0 for n in miners]
    total_em=sum(emissions)
    top=sorted(emissions,reverse=True)
    top10=sum(top[:10])/total_em if total_em else 0
    active=sum(1 for n in miners if (n.get("incentive",0) or 0)>0)
    # Weight-setting is validator work; miners are not expected to update weights,
    # so staleness is measured on validators only.
    stale=sum(1 for n in vals if blocks_since_update(n)>5000)
    vtrust=[n.get("vtrust",0) or 0 for n in vals]
    avg_vt=sum(vtrust)/len(vtrust) if vtrust else 0
    # health score 0-100: activity, decentralization, validator trust, freshness
    act=active/max(len(miners),1)
    dec=1-gini(emissions)
    fresh=1-stale/max(len(vals),1)
    score=round(100*(0.35*act+0.30*dec+0.20*min(avg_vt,1)+0.15*fresh),1)
    flags=[]
    if top10>0.8: flags.append("HIGH emission concentration: top10 miners >80%")
    if act<0.2: flags.append("LOW miner activity: <20% earning incentive")
    if avg_vt<0.5 and vals: flags.append("LOW validator trust average")
    if vals and stale>len(vals)*0.5: flags.append("MANY stale validators (>5000 blocks since weight update)")
    return {"netuid":subnet.get("id"),"name":subnet.get("name"),"price_tao":subnet.get("price"),
      "neurons":len(neurons),"miners":len(miners),"validators":len(vals),
      "active_miners":active,"active_ratio":round(act,3),
      "emission_gini":gini(emissions),"top10_emission_share":round(top10,3),
      "avg_validator_trust":round(avg_vt,3),"stale_validators":stale,
      "health_score":score,"flags":flags}

def main():
    p=argparse.ArgumentParser(description="SubnetScope: Bittensor subnet health analyzer")
    p.add_argument("netuids",nargs="+",type=int,help="subnet netuids, e.g. 1 64")
    p.add_argument("--json",action="store_true")
    a=p.parse_args()
    reports=[]
    for n in a.netuids:
        try: reports.append(analyze(fetch(n)))
        except Exception as e: reports.append({"netuid":n,"error":str(e)})
    if a.json: print(json.dumps(reports,indent=2)); return
    for r in reports:
        if "error" in r: print(f"SN{r['netuid']}: ERROR {r['error']}"); continue
        print(f"\nSN{r['netuid']} {r['name']}  health={r['health_score']}/100  price={r['price_tao']} TAO")
        print(f"  neurons={r['neurons']} miners={r['miners']} validators={r['validators']} active_miners={r['active_miners']} ({r['active_ratio']:.0%})")
        print(f"  emission Gini={r['emission_gini']} top10_share={r['top10_emission_share']:.0%} avg_vtrust={r['avg_validator_trust']} stale_validators={r['stale_validators']}")
        for f in r["flags"]: print(f"  ⚠ {f}")
        if not r["flags"]: print("  ✓ no red flags")
if __name__=="__main__": main()
