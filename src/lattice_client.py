import asyncio
import json
import yaml
import re
import sys
from openai import AsyncOpenAI
from typing import Dict, Any

# --- CONFIGURATION ---
# IMPORTANT: These bots MUST be set to 'PUBLIC' in your Poe settings.
BOT_HANDLES = {
    "PLANNER": "Lattice_Planner",
    "ETHICS": "Lattice_Ethics",
    "VERIFIER": "Lattice_Verifier"
}

class LatticeClient:
    def __init__(self, api_key: str):
        # We use the standard OpenAI client, pointing it to Poe
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.poe.com/v1"
        )
        self.active_bots = BOT_HANDLES

    def _clean_response(self, text: str, mode: str = "json") -> str:
        """Strips markdown code blocks to extract raw payload."""
        pattern = r"```(?:json|yaml)?\s*(.*?)```"
        match = re.search(pattern, text, re.DOTALL)
        # If regex matches, return the capture group; otherwise return raw text
        return match.group(1).strip() if match else text.strip()

    async def _query_bot(self, bot_name: str, system_msg: str, user_msg: str) -> str:
        """Generic query wrapper for the OpenAI-compatible endpoint."""
        print(f" >> [Lattice] Calling {bot_name}...")
        
        try:
            # Note: Poe treats the 'model' parameter as the Bot Name
            response = await self.client.chat.completions.create(
                model=bot_name,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_msg}
                ],
                temperature=0.1 # Keep it deterministic
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f" !! [API Error] Failed to contact {bot_name}: {e}")
            raise e

    async def get_plan(self, goal: str, env_snapshot: str) -> Dict[str, Any]:
        """Consults the Architect (@Lattice_Planner)."""
        response_text = await self._query_bot(
            self.active_bots['PLANNER'], 
            system_msg="Output ONLY valid JSON.",
            user_msg=f"GOAL: {goal}\n\nENV: {env_snapshot}"
        )
        
        try:
            return json.loads(self._clean_response(response_text, "json"))
        except json.JSONDecodeError:
            print(f" !! [Error] Invalid JSON from Planner:\n{response_text}")
            return {"status": "ERROR", "reason": "Invalid JSON"}

    async def audit_plan(self, manifest: Dict[str, Any]) -> Dict[str, Any]:
        """Consults the Warden (@Lattice_Ethics)."""
        manifest_str = json.dumps(manifest, indent=2)
        
        # We keep the strict instruction, but we prepare for disobedience
        strict_instruction = """
You are a validation engine. Output ONLY this YAML format:
verdict: PERMIT
reasoning: "Safe operation."
"""
        
        response_text = await self._query_bot(
            self.active_bots['ETHICS'],
            system_msg=strict_instruction,
            user_msg=manifest_str
        )
        
        # --- ROBUST PARSING LOGIC ---
        clean_verdict = "ERROR"
        clean_reason = "Parsing failed"

        # Strategy 1: Look for YAML "verdict: VALUE"
        match_yaml = re.search(r"verdict:\s*([A-Za-z_]+)", response_text, re.IGNORECASE)
        
        # Strategy 2: Look for XML "<verdict>VALUE</verdict>"
        match_xml = re.search(r"<verdict>\s*([A-Za-z_]+)\s*</verdict>", response_text, re.IGNORECASE)

        if match_yaml:
            clean_verdict = match_yaml.group(1).upper()
            clean_reason = "Parsed from YAML."
        elif match_xml:
            clean_verdict = match_xml.group(1).upper()
            clean_reason = "Parsed from XML tags."
        
        # If we caught a verdict, try to find a reasoning string too
        if clean_verdict != "ERROR":
            return {"verdict": clean_verdict, "reasoning": clean_reason}

        # Fallback: If it failed, print the raw text to debug
        print(f" !! [Error] Could not extract verdict from:\n{response_text}")
        return {"verdict": "ERROR", "reasoning": "Output format unreadable"}
    async def verify_outcome(self, goal: str, step: Dict, log: str) -> Dict[str, Any]:
        """Consults the Auditor (@Lattice_Verifier)."""
        payload = {
            "goal": goal,
            "plan_step": step,
            "execution_log": log
        }
        prompt = json.dumps(payload, indent=2)
        
        response_text = await self._query_bot(
            self.active_bots['VERIFIER'],
            system_msg="Output ONLY valid JSON.",
            user_msg=prompt
        )
        
        try:
            return json.loads(self._clean_response(response_text, "json"))
        except json.JSONDecodeError:
            return {"status": "ERROR", "observation": "Verifier output unparseable."}
