import mcp.types as types
import json

def register_tools(app):
    
    @app.server.list_tools()
    async def list_tools() -> list[types.Tool]:
        return [
            types.Tool(
                name="search_skills",
                description="Search skills by tags",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "tags": { "type": "array", "items": {"type": "string"}, "description": "Tags to filter by. OR logic by default." },
                        "match": { "type": "string", "enum": ["or", "and"], "description": "Tag matching: 'or' (default) means any tag matches, 'and' means all tags must match" }
                    }
                }
            ),
            types.Tool(
                name="get_skill",
                description="Get a skill by ID",
                inputSchema={"type": "object", "properties": {"id": {"type": "string", "description": "Content ID"}}, "required": ["id"]}
            ),
            types.Tool(
                name="search_rules",
                description="Search rules by tags",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "tags": { "type": "array", "items": {"type": "string"} },
                        "match": { "type": "string", "enum": ["or", "and"] }
                    }
                }
            ),
            types.Tool(
                name="get_rule",
                description="Get a rule by ID",
                inputSchema={"type": "object", "properties": {"id": {"type": "string", "description": "Content ID"}}, "required": ["id"]}
            ),
            types.Tool(
                name="search_agents",
                description="Search agents by tags",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "tags": { "type": "array", "items": {"type": "string"} },
                        "match": { "type": "string", "enum": ["or", "and"] }
                    }
                }
            ),
            types.Tool(
                name="get_agent",
                description="Get an agent by ID",
                inputSchema={"type": "object", "properties": {"id": {"type": "string", "description": "Content ID"}}, "required": ["id"]}
            )
        ]

    @app.server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
        if name.startswith("search_"):
            ctype = name.split("_")[1] # skills, rules, agents
            loader = getattr(app, ctype, None)
            if loader:
                tags = arguments.get("tags", None)
                match = arguments.get("match", "or")
                results = loader.search(tags, match)
                text = json.dumps([r.model_dump(exclude={"content", "raw_content"}) for r in results], indent=2)
                return [types.TextContent(type="text", text=text)]
            
        elif name.startswith("get_"):
            ctype = name.split("_")[1] + "s" # skill -> skills
            loader = getattr(app, ctype, None)
            if loader:
                item_id = arguments.get("id")
                if not item_id:
                    raise ValueError("Error: id is required")
                item = loader.get(item_id)
                if not item:
                    raise ValueError(f"not found")
                return [types.TextContent(type="text", text=item.raw_content)]

        raise ValueError(f"Unknown tool: {name}")
