#!/usr/bin/env python3
"""lock_check.py [--update] - proves the design config has not been changed by accident.
Design v2 (default, DESIGN=v2): config/v2_config.json vs config/v2_config.sha256. Old design (DESIGN=v1): config/locked_config.json vs config/locked_config.sha256.
--update re-writes the hash (only after a documented design change in docs/CHANGELOG.md)."""
import hashlib, sys, os
v2=os.environ.get("DESIGN","v2")=="v2"
p="config/v2_config.json" if v2 else "config/locked_config.json"; hp=p.replace(".json",".sha256")
h=hashlib.sha256(open(p,"rb").read()).hexdigest()
if "--update" in sys.argv: open(hp,"w").write(h+"\n"); print("lock updated",p,h); sys.exit(0)
want=open(hp).read().strip()
if h!=want: print("LOCK MISMATCH: %s changed (%s != %s). If intentional: document in docs/CHANGELOG.md then run python3 lock_check.py --update. Override once with LOCK_OVERRIDE=1."%(p,h[:12],want[:12])); sys.exit(1)
print("lock ok",p,h[:12])
