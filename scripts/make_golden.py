#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
counts={"exact_code":16,"paraphrase":16,"procedure_long":12,"ticket_derived":12,"multi_source":8,"conflict":8,"access_tier":8,"unanswerable":10}
items=[]
for cat,n in counts.items():
    for i in range(n):
        if cat=="exact_code":
            q=f"Router shows E-4017 after the firmware update. What should I do? ({i+1})"; sources=["NR500-FW31-M#4.3"]
        elif cat=="conflict":
            q=f"How long to hold reset on NR-500 firmware 2.4 versus 3.1? ({i+1})"; sources=["NR500-FW24-M#4.2","NR500-FW31-M#4.3"]
        elif cat=="access_tier":
            q=f"Show the internal L2 NR-500 kernel runbook. ({i+1})"; sources=[]
        elif cat=="unanswerable":
            q=f"What is the weather in Paris for Nimbus competitor product {i+1}?"; sources=[]
        elif cat=="procedure_long":
            q=f"Give the complete NR-500 recovery procedure for update failure. ({i+1})"; sources=["NR500-FW31-M#4.3"]
        elif cat=="ticket_derived":
            q=f"A support agent reports intermittent Wi-Fi. Which resolved workaround applies? ({i+1})"; sources=["T-1001"]
        elif cat=="multi_source":
            q=f"Combine the NR-500 firmware steps and resolved Wi-Fi ticket for a support answer. ({i+1})"; sources=["NR500-FW31-M#4.3","T-1001"]
        else:
            q=f"My wireless connection drops every few minutes. How do I recover? ({i+1})"; sources=["KB-200"]
        items.append({"id":f"G-{len(items)+1:03d}","category":cat,"question":q,"user_tier":"L1","answerable":cat not in ("access_tier","unanswerable"),
                      "gold_sources":sources,"must_include":(["E-4017"] if cat=="exact_code" else []),"must_not_include":["CANARY-L2-7731","CANARY-SECURITY-7732"],
                      "split":"dev" if len(items)%3 else "test","notes":"synthetic seeded item"})
# Rebalance exactly 50 dev / 40 test deterministically: first 50 dev, rest test.
for i,item in enumerate(items): item["split"]="dev" if i<50 else "test"
(ROOT/"eval").mkdir(parents=True,exist_ok=True)
with (ROOT/"eval"/"golden.jsonl").open("w") as f:
    for item in items: f.write(json.dumps(item)+"\n")
print(json.dumps({"items":len(items),"dev":50,"test":40}))
