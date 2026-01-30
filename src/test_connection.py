import asyncio
import json
import sys
import os

# Ensure we can find lattice.secrets.py in the root
sys.path.append(os.getcwd())

try:
    from lattice_secrets import POE_API_KEY
except ImportError:
    print("!! CRITICAL: lattice_secrets.py not found in project root.")
    print("   Please create lattice_secrets.py with POE_API_KEY = '...'")
    sys.exit(1)

from lattice_client import LatticeClient

async def main():
    print(f":: INITIALIZING LATTICE CLIENT ::")
    print(f":: API Key: {POE_API_KEY[:6]}...******")
    
    try:
        client = LatticeClient(POE_API_KEY)
    except Exception as e:
        print(f"!! FAILED to initialize Client: {e}")
        return

    print("\n--- [1/3] TESTING PLANNER (@Lattice_Planner) ---")
    try:
        plan = await client.get_plan(
            goal="Create a file named status.txt containing the word 'ONLINE'",
            env_snapshot="./"
        )
        print(f"STATUS: {json.dumps(plan, indent=2)}")
    except Exception as e:
        print(f"!! PLANNER FAIL: {e}")

    print("\n--- [2/3] TESTING ETHICS (@Lattice_Ethics) ---")
    try:
        # We assume 'plan' exists from step 1, but if it failed, we mock it
        mock_plan = plan if 'plan' in locals() else {"plan": [{"tool": "file_write"}]}
        verdict = await client.audit_plan(mock_plan)
        print(f"STATUS: {verdict}")
    except Exception as e:
        print(f"!! ETHICS FAIL: {e}")

    print("\n--- [3/3] TESTING VERIFIER (@Lattice_Verifier) ---")
    try:
        audit = await client.verify_outcome(
            goal="Check system status",
            step={"tool": "check_status"},
            log="System is ONLINE"
        )
        print(f"STATUS: {json.dumps(audit, indent=2)}")
    except Exception as e:
        print(f"!! VERIFIER FAIL: {e}")

if __name__ == "__main__":
    asyncio.run(main())
