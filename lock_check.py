#!/usr/bin/env python3
"""lock_check.py [--update] - proves config/locked_config.json has not been changed by accident.
Compares its SHA-256 with config/locked_config.sha256. --update re-writes the hash (only after a documented design change)."""
import hashlib, sys
p="config/locked_config.json"; h=hashlib.sha256(open(p,"rb").read()).hexdigest()
if "--update" in sys.argv: open("config/locked_config.sha256","w").write(h+"\n"); print("lock updated",h); sys.exit(0)
want=open("config/locked_config.sha256").read().strip()
if h!=want: print("LOCK MISMATCH: config/locked_config.json changed (%s != %s). If intentional: document in docs/CHANGELOG.md then run python3 lock_check.py --update. Override once with LOCK_OVERRIDE=1."%(h[:12],want[:12])); sys.exit(1)
print("lock ok",h[:12])
