#!/usr/bin/env python3
"""
setup_credentials.py
--------------------
Interactive helper to configure AACT and WRDS credentials
before running clinical_trial_signal.ipynb.

Usage:
    python setup_credentials.py
"""

import os
import getpass
import subprocess
import sys
from pathlib import Path

print("=" * 60)
print("Clinical Trial Alpha Signal — Credential Setup")
print("=" * 60)

# ── AACT ──────────────────────────────────────────────────────────────────────
print("\n[1/2] AACT Database (free)")
print("      Register at: https://aact.ctti-clinicaltrials.org/users/sign_up")
print()

aact_user = input("  AACT username: ").strip()
aact_pass = getpass.getpass("  AACT password: ")

# ── WRDS ──────────────────────────────────────────────────────────────────────
print("\n[2/2] WRDS Credentials")
print("      Yale SOM users: https://wrds-www.wharton.upenn.edu/")
print()

wrds_user = input("  WRDS username: ").strip()

# ── Write to .env file ────────────────────────────────────────────────────────
env_path = Path(".env")
with open(env_path, "w") as f:
    f.write(f"AACT_USER={aact_user}\n")
    f.write(f"AACT_PASS={aact_pass}\n")
    f.write(f"WRDS_USER={wrds_user}\n")

print(f"\n✓  Credentials written to {env_path.absolute()}")
print("   Load them before launching Jupyter with:")
print("   export $(cat .env | xargs) && jupyter notebook clinical_trial_signal.ipynb")

# ── Also write WRDS pgpass entry ──────────────────────────────────────────────
pgpass_path = Path.home() / ".pgpass"
wrds_pgpass_line = f"wrds-pgdata.wharton.upenn.edu:9737:wrds:{wrds_user}:*\n"

write_pgpass = input(f"\n  Add WRDS entry to ~/.pgpass? (y/n): ").strip().lower()
if write_pgpass == 'y':
    wrds_pass = getpass.getpass("  WRDS password (for pgpass): ")
    pgpass_line = f"wrds-pgdata.wharton.upenn.edu:9737:wrds:{wrds_user}:{wrds_pass}\n"
    
    existing = ""
    if pgpass_path.exists():
        existing = pgpass_path.read_text()
    
    if "wrds-pgdata" not in existing:
        with open(pgpass_path, "a") as f:
            f.write(pgpass_line)
        os.chmod(pgpass_path, 0o600)
        print(f"  ✓  WRDS entry added to {pgpass_path}")
    else:
        print(f"  ⚠  WRDS entry already exists in {pgpass_path}, skipping.")

print("\n✓  Setup complete. Run the notebook:")
print("   export $(cat .env | xargs)")
print("   jupyter notebook clinical_trial_signal.ipynb")
