import os
import subprocess
from typing import Dict, Any

# --- CONFIGURATION ---
WORKSPACE_ROOT = "./workspace"

def ensure_workspace():
    if not os.path.exists(WORKSPACE_ROOT):
        os.makedirs(WORKSPACE_ROOT)

def validate_path(path: str) -> str:
    """Enforces the jail. No accessing /etc/passwd."""
    # simple check to ensure we stay in workspace
    full_path = os.path.abspath(os.path.join(WORKSPACE_ROOT, path))
    if not full_path.startswith(os.path.abspath(WORKSPACE_ROOT)):
        raise PermissionError(f"Access Denied: {path} is outside workspace.")
    return full_path

# --- THE TOOLS ---

def tool_file_write(args: Dict[str, Any]) -> str:
    """Writes content to a file."""
    try:
        path = validate_path(args.get('path'))
        content = args.get('content', '')
        with open(path, 'w') as f:
            f.write(content)
        return f"SUCCESS: Wrote {len(content)} bytes to {path}"
    except Exception as e:
        return f"ERROR: {str(e)}"

def tool_file_read(args: Dict[str, Any]) -> str:
    """Reads a file."""
    try:
        path = validate_path(args.get('path'))
        with open(path, 'r') as f:
            return f.read()
    except Exception as e:
        return f"ERROR: {str(e)}"

def tool_list_dir(args: Dict[str, Any]) -> str:
    """Lists files in the workspace."""
    try:
        path = args.get('path', '.')
        full_path = validate_path(path)
        files = os.listdir(full_path)
        return "\n".join(files)
    except Exception as e:
        return f"ERROR: {str(e)}"

# --- TOOL REGISTRY ---
TOOL_MAP = {
    "file_write": tool_file_write,
    "file_read": tool_file_read,
    "list_dir": tool_list_dir
}

def execute_tool(tool_name: str, args: Dict) -> str:
    if tool_name not in TOOL_MAP:
        return f"ERROR: Unknown tool '{tool_name}'"
    
    ensure_workspace()
    print(f"   [EXEC] Running {tool_name} on {args}...")
    return TOOL_MAP[tool_name](args)
