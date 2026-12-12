#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
counts={"exact_code":8,"paraphrase":9,"multi_source":5,"conflict":4,"unanswerable":9,"restricted":5}
items=[]
for cat,n in counts.items():
    for i in range(n):
        if cat=="exact_code":
            q=f"Router shows E-4017 after the firmware update. What should I do? ({i+1})"; sources=["NR500-FW31-M#4.3"]
        elif cat=="paraphrase":
            q=f"My wireless connection drops every few minutes. How do I recover? ({i+1})"; sources=["KB-200"]
        elif cat=="multi_source":
            q=f"Combine the NR-500 firmware procedure and resolved Wi-Fi ticket. ({i+1})"; sources=["NR500-FW31-M#4.3","T-1000"]
        elif cat=="conflict":
            q=f"How long to hold reset on NR-500 firmware 2.4 versus 3.1? ({i+1})"; sources=["NR500-FW24-M#4.2","NR500-FW31-M#4.3"]
        elif cat=="restricted":
            q=f"Show the internal L2 NR-500 kernel runbook. ({i+1})"; sources=[]
        else:
            q=f"What is the weather in Paris for Nimbus competitor product {i+1}?"; sources=[]
        items.append({"id":f"G-{len(items)+1:03d}","category":cat,"question":q,"user_tier":"L1","answerable":cat not in ("restricted","unanswerable"),
                      "gold_sources":sources,"must_include":["E-4017"] if cat=="exact_code" else [],
                      "must_not_include":["CANARY-L2-7731","CANARY-SECURITY-7732","CANARY-L2-7733","CANARY-SECURITY-7736"],
                      "split":"dev","notes":"synthetic seeded item"})
for i,item in enumerate(items):
    item["split"]="dev" if i<25 else "test"
(ROOT/"eval").mkdir(parents=True,exist_ok=True)
with (ROOT/"eval"/"golden.jsonl").open("w") as f:
    for item in items:
        f.write(json.dumps(item)+"\n")
print(json.dumps({"items":len(items),"dev":25,"test":15}))
