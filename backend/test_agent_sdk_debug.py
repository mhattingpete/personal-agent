"""
Debug script to test Agent SDK with better error visibility.
"""

import asyncio
import sys
from claude_agent_sdk import query, ClaudeAgentOptions, ProcessError, CLINotFoundError


async def test_basic_query():
    """Test basic Agent SDK query."""

    print("Testing basic Agent SDK query...")
    print("-" * 60)

    try:
        options = ClaudeAgentOptions(
            system_prompt="You are a helpful assistant. Respond ONLY with JSON.",
            permission_mode='bypassPermissions',
            model="haiku"  # Claude 4.5 Haiku
        )

        prompt = """Respond with this exact JSON:
{
    "test": "success",
    "message": "Hello from Agent SDK"
}"""

        print(f"Prompt: {prompt}\n")
        print("Calling Agent SDK...\n")

        full_response = ""
        async for message in query(prompt=prompt, options=options):
            print(f"Message chunk: {message}")
            full_response += str(message)

        print(f"\nFull response: {full_response}")
        print("\n✅ Test completed successfully")

    except CLINotFoundError as e:
        print(f"❌ Claude CLI not found: {e}")
        print("Install with: npm install -g @anthropic-ai/claude-code")
        sys.exit(1)

    except ProcessError as e:
        print(f"❌ Process error:")
        print(f"  Exit code: {e.exit_code}")
        print(f"  Error: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"❌ Unexpected error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(test_basic_query())
