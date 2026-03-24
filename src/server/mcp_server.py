from pathlib import Path
from mcp.server import Server
from domain.loader import ContentLoader

class LazyContextApp:
    def __init__(self, content_root: Path):
        self.server = Server("mcp-lazy-context")
        
        print("Initializing MCP Lazy Context Server...")
        self.skills = ContentLoader(content_root / "skills")
        self.rules = ContentLoader(content_root / "rules")
        self.agents = ContentLoader(content_root / "agents")
        
        print(f"Loaded {len(self.skills.items)} skills, "
              f"{len(self.rules.items)} rules, "
              f"{len(self.agents.items)} agents.")
              
        self.register_handlers()

    def register_handlers(self):
        from .tools import register_tools
        from .resources import register_resources
        register_tools(self)
        register_resources(self)
