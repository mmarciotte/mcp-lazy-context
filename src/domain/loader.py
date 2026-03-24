import os
import frontmatter
from pathlib import Path
from typing import List, Optional, Dict
from pydantic import ValidationError

from .models import ContentItem, ContentSummary

class ContentLoader:
    def __init__(self, directory: Path):
        self.directory = directory
        self.items: Dict[str, ContentItem] = {}
        self.load_all()

    def load_all(self):
        self.items.clear()
        if not self.directory.exists() or not self.directory.is_dir():
            return
            
        for filepath in self.directory.glob("*.md"):
            try:
                item = self._parse_file(filepath)
                if item:
                    self.items[item.id] = item
            except Exception as e:
                # In a real system we would use a logger
                print(f"Warning: Failed to load {filepath}: {e}")

    def _parse_file(self, filepath: Path) -> Optional[ContentItem]:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                raw_content = f.read()
                f.seek(0)
                post = frontmatter.load(f)
        except Exception as e:
            print(f"Warning: Skipping {filepath}; unparseable file: {e}")
            return None

        # description is required
        if 'description' not in post.metadata:
            print(f"Warning: Skipping {filepath}; missing description")
            return None
            
        description = post.metadata['description']
        
        # tags validation
        tags = post.metadata.get('tags', ['core'])
        if not isinstance(tags, list):
            print(f"Warning: Skipping {filepath}; invalid tags type")
            return None
            
        content = post.content
        item_id = filepath.stem
        
        # determine title
        title = self._extract_title(content)
        if not title:
            # Derived fallback: "code-review" -> "Code review"
            title = item_id.replace('-', ' ').capitalize()

        try:
            return ContentItem(
                id=item_id,
                title=title,
                description=description,
                tags=tags,
                content=content,
                raw_content=raw_content
            )
        except ValidationError as e:
            print(f"Warning: Skipping {filepath}; validation error: {e}")
            return None

    def _extract_title(self, content: str) -> Optional[str]:
        for line in content.splitlines():
            if line.startswith("# "):
                return line[2:].strip()
        return None

    def search(self, tags: Optional[List[str]] = None, match: str = "or") -> List[ContentSummary]:
        if tags is None or len(tags) == 0:
            return [ContentSummary(**item.model_dump()) for item in self.items.values()]

        search_tags = {t.lower() for t in tags}
        results = []
        for item in self.items.values():
            item_tags = {t.lower() for t in item.tags}
            if match == "and":
                if search_tags.issubset(item_tags):
                    results.append(item)
            else: # "or"
                if search_tags.intersection(item_tags):
                    results.append(item)
                    
        return [ContentSummary(**item.model_dump()) for item in results]

    def get(self, item_id: str) -> Optional[ContentItem]:
        return self.items.get(item_id)
        
    def get_all(self) -> List[ContentItem]:
        return list(self.items.values())
