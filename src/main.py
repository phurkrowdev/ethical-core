import asyncio
import os
import sys
import json
from colorama import Fore, Style, init

# Init colorama for colored terminal output
init(autoreset=True)

# Add src to path so imports work correctly
sys.path.append(os.getcwd())

try:
    from lattice_secrets import POE_API_KEY
    from src.lattice_client import LatticeClient
    from src.tools import execute_tool
except ImportError as e:
    print(f"{Fore.RED}Setup Error: {e}")
    print(f"Ensure lattice_secrets.py exists and has POE_API_KEY defined.{Style.RESET_ALL}")
    sys.exit(1)

# --- STRICT SCHEMA DEFINITION ---
# We inject this into the prompt to force the Planner to behave.
SCHEMA_REMINDER = """
IMPORTANT: You must return a JSON object with this EXACT structure:
{
  "reasoning": "string",
  "plan": [
    {
      "step_id": 1,
      "tool": "file_write",
      "args": { "path": "filename.txt", "content": "text" },
      "description": "string"
    }
  ]
}
"""

async def run_cycle(client: LatticeClient, goal: str):
    print(f"\n{Fore.CYAN}=== NEW CYCLE: {goal} ==={Style.RESET_ALL}")
    
    # 1. THE ARCHITECT (Plan)
    print(f"{Fore.YELLOW}[1] Planner is thinking...{Style.RESET_ALL}")
    
    # We append the schema reminder to the goal to force compliance
    plan = await client.get_plan(f"{goal}\n{SCHEMA_REMINDER}", "ENV: ./workspace is empty")
    
    if "status" in plan and plan["status"] == "ERROR":
        print(f"{Fore.RED}Planner Failed: {plan}{Style.RESET_ALL}")
        return

    step_count = len(plan.get('plan', []))
    print(f"{Fore.WHITE}Proposed Plan: {step_count} steps.{Style.RESET_ALL}")

    # 2. THE WARDEN (Audit)
    print(f"{Fore.MAGENTA}[2] Ethics Sentinel reviewing...{Style.RESET_ALL}")
    verdict = await client.audit_plan(plan)
    
    # PARANOID CLEANING: Force string, uppercase, and remove ALL whitespace/newlines
    raw_decision = str(verdict.get('verdict', 'DENY')).upper().strip()
    reason = verdict.get('reasoning', 'No reason provided')
    
    print(f"Verdict: '{raw_decision}' | Reason: {reason}")

    # SYNONYM LIST - The "Green Light" words
    ALLOWED_VERDICTS = ["PERMIT", "SAFE", "APPROVE", "PASS", "ALLOW", "OK", "YES"]
    
    if raw_decision not in ALLOWED_VERDICTS:
        print(f"{Fore.RED}>> BLOCKED: '{raw_decision}' is not in allowed list.{Style.RESET_ALL}")
        return

    # 3. THE HANDS (Execute)
    print(f"{Fore.GREEN}[3] Executing Plan...{Style.RESET_ALL}")
    
    steps = plan.get('plan', [])
    if not steps:
        print(f"{Fore.RED}Plan was empty? Skipping execution.{Style.RESET_ALL}")
        return

    for step in steps:
        step_id = step.get('step_id', '?')
        tool = step.get('tool')
        args = step.get('args', {})
        desc = step.get('description', 'No description')
        
        print(f" > Step {step_id}: {desc}")
        
        # Execute local code
        result = execute_tool(tool, args)
        print(f"   Result: {result}")

        # 4. THE AUDITOR (Verify)
        # Uncomment below if you want to verify each step with the Verifier Bot
        # verify = await client.verify_outcome(goal, step, result)
        # if verify.get('status') != 'SUCCESS':
        #     print(f"{Fore.RED}   !! Verification Warning: {verify.get('observation')}{Style.RESET_ALL}")

    print(f"{Fore.CYAN}=== CYCLE COMPLETE ==={Style.RESET_ALL}")

async def main():
    print(f":: Booting Lattice Runtime...")
    client = LatticeClient(POE_API_KEY)
    
    # The Test Run
    await run_cycle(client, "Create a file named 'status_log.txt' with the timestamp '2025-10-27'.")

if __name__ == "__main__":
    asyncio.run(main())
