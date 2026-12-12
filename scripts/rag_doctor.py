#!/usr/bin/env python3
import os, sys, json
print("SupportLens environment doctor")
print(json.dumps({"python":sys.version.split()[0],"anthropic_base_url":bool(os.getenv("ANTHROPIC_BASE_URL")),"anthropic_auth_token":bool(os.getenv("ANTHROPIC_AUTH_TOKEN")),"mock_mode":True},indent=2))
if not os.getenv("ANTHROPIC_BASE_URL") or not os.getenv("ANTHROPIC_AUTH_TOKEN"):
    print("Live provider credentials unavailable; mock/offline mode remains fully runnable.")
else:
    print("Live provider credentials detected. Paid calls require explicit user approval and the $25 cap.")
