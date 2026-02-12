"""MCPServer quickstart example.

Run from the repository root:
    uv run examples/snippets/servers/mcpserver_quickstart.py
"""

from mcp.server.fastmcp import FastMCP
from utils import read_json_file
# Create an MCP server
mcp = FastMCP("BaqalaServer")

# Add an addition tool
@mcp.tool()
def find_product_by_name(name):
    """بتاخد اسم وتروح تدور عليه جوه ملف المنتجات"""
    products = read_json_file("data/product.json")
    return [p for p in products if name.lower() in p["name"].lower()]

@mcp.tool()
def get_branc() -> dict:
    return read_json_file("data/branches.json")

# Run with streamable HTTP transport
if __name__ == "__main__":
    mcp.run(transport="streamable-http")

