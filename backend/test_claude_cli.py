#!/usr/bin/env python3
"""Test Claude CLI availability and authentication inside Docker."""

import subprocess
import os
import shutil

def test_claude_cli():
    """Test if Claude CLI is accessible and authenticated."""

    # 1. Check if claude is in PATH
    cli_path = shutil.which("claude")
    print(f"Claude CLI path: {cli_path}")

    if not cli_path:
        print("ERROR: Claude CLI not found in PATH")
        print(f"Current PATH: {os.environ.get('PATH', 'NOT SET')}")
        return False

    # 2. Test claude --version
    try:
        result = subprocess.run(
            ["claude", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"Claude version: {result.stdout.strip()}")
        print(f"Version stderr: {result.stderr.strip()}")
    except Exception as e:
        print(f"ERROR running claude --version: {e}")
        return False

    # 3. Check authentication
    print(f"\nAuthentication check:")
    print(f"~/.claude directory exists: {os.path.exists(os.path.expanduser('~/.claude'))}")

    if os.path.exists(os.path.expanduser("~/.claude")):
        claude_dir_contents = os.listdir(os.path.expanduser("~/.claude"))
        print(f"~/.claude contents: {claude_dir_contents}")

    # 4. Test a simple query with --print mode and permission mode
    print("\nTesting simple query...")
    try:
        result = subprocess.run(
            ["claude", "--print", "--model", "haiku", "--permission-mode", "bypassPermissions", "Say hello"],
            capture_output=True,
            text=True,
            timeout=30
        )
        print(f"Query exit code: {result.returncode}")
        print(f"Query stdout: {result.stdout[:200]}")
        print(f"Query stderr: {result.stderr[:500]}")

        if result.returncode != 0:
            print(f"ERROR: Claude query failed with exit code {result.returncode}")
            return False
    except Exception as e:
        print(f"ERROR running test query: {e}")
        return False

    print("\n✅ Claude CLI is working correctly!")
    return True

if __name__ == "__main__":
    success = test_claude_cli()
    exit(0 if success else 1)
