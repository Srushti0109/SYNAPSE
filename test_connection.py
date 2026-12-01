
import asyncio
import json
import httpx


# CHANGE THIS TO YOUR PUBLIC MCP SERVER URL
MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"


async def main():

    print("\n========== SYNAPSE MCP TEST ==========\n")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"
    }

    async with httpx.AsyncClient(timeout=60) as client:

        # STEP 1: Initialize connection
        print("[1] Initializing MCP connection...")

        initialize_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {
                    "name": "SYNAPSE-Test-Client",
                    "version": "1.0.0"
                }
            }
        }

        response = await client.post(
            MCP_SERVER_URL,
            json=initialize_payload,
            headers=headers
        )

        print("HTTP STATUS:", response.status_code)
        response.raise_for_status()

        print("INITIALIZATION RESPONSE:")
        print(response.text)

        session_id = response.headers.get("mcp-session-id")

        if session_id:
            headers["mcp-session-id"] = session_id

        # STEP 2: Send initialized notification
        await client.post(
            MCP_SERVER_URL,
            json={
                "jsonrpc": "2.0",
                "method": "notifications/initialized"
            },
            headers=headers
        )

        # STEP 3: List tools
        print("\n[2] Fetching available tools...")

        list_payload = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }

        response = await client.post(
            MCP_SERVER_URL,
            json=list_payload,
            headers=headers
        )

        response.raise_for_status()

        print("\nTOOLS RESPONSE:")
        print(response.text)

        # Parse JSON or SSE response
        result = None

        for line in response.text.splitlines():
            if line.startswith("data:"):
                result = json.loads(line[5:].strip())
                break

        if result is None:
            result = response.json()

        tools = result.get("result", {}).get("tools", [])

        print("\nREGISTERED TOOLS:")

        if not tools:
            print("No tools found.")
            return

        for index, tool in enumerate(tools, 1):
            print(f"{index}. {tool['name']}")
            print("   Description:", tool.get("description", ""))

        # STEP 4: Execute first tool
        print("\n[3] Testing first registered tool...")

        first_tool = tools[0]

        print("Tool selected:", first_tool["name"])

        # Empty arguments are suitable only if the tool has no
        # required input parameters.
        required = first_tool.get(
            "inputSchema", {}
        ).get("required", [])

        if required:
            print(
                "Tool requires arguments:",
                required
            )
            print(
                "Provide valid arguments before executing this tool."
            )
            return

        call_payload = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": first_tool["name"],
                "arguments": {}
            }
        }

        response = await client.post(
            MCP_SERVER_URL,
            json=call_payload,
            headers=headers
        )

        print("\nTOOL CALL STATUS:", response.status_code)
        response.raise_for_status()

        print("\nTOOL EXECUTION RESULT:")
        print(response.text)

    print("\n========== TEST COMPLETED ==========")


if __name__ == "__main__":
    asyncio.run(main())
