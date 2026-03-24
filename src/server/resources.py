import mcp.types as types

def register_resources(app):
    @app.server.list_resources()
    async def list_resources() -> list[types.Resource]:
        resources = []
        for ctype in ["skills", "rules", "agents"]:
            loader = getattr(app, ctype, None)
            if loader:
                for item in loader.get_all():
                    resources.append(
                        types.Resource(
                            uri=f"{ctype}://{item.id}",
                            name=item.title,
                            description=item.description,
                            mimeType="text/markdown"
                        )
                    )
        return resources

    @app.server.read_resource()
    async def read_resource(uri: str) -> str | bytes:
        try:
            protocol, item_id = uri.split("://")
            loader = getattr(app, protocol, None)
            if loader:
                item = loader.get(item_id)
                if item:
                    return item.raw_content
        except ValueError:
            pass
            
        raise ValueError(f"Resource not found: {uri}")
