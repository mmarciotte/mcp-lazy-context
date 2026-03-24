import pytest
from domain.loader import ContentLoader

def test_loader_valid_files(temp_content_dir):
    loader = ContentLoader(temp_content_dir / "skills")
    assert len(loader.items) == 1
    
    item = loader.get("code-review")
    assert item is not None
    assert item.id == "code-review"
    assert item.title == "Code Review"
    assert item.description == "How to review code"
    assert item.tags == ["core", "check"]
    assert "Do it well." in item.content
    assert item.raw_content.startswith("---")

def test_loader_invalid_files_skipped(temp_content_dir):
    loader = ContentLoader(temp_content_dir / "skills")
    assert "invalid-skill" not in loader.items

    rloader = ContentLoader(temp_content_dir / "rules")
    assert "bad-tags" not in rloader.items

def test_loader_derived_title(temp_content_dir):
    loader = ContentLoader(temp_content_dir / "rules")
    item = loader.get("python-guidelines")
    assert item is not None
    assert item.title == "Python guidelines" # derived from id python-guidelines -> Python guidelines

def test_search_or_and(temp_content_dir):
    loader = ContentLoader(temp_content_dir / "skills")
    
    # Empty tags -> all
    assert len(loader.search()) == 1
    assert len(loader.search([])) == 1

    # OR match
    assert len(loader.search(["core", "unknown"], match="or")) == 1
    assert len(loader.search(["unknown"], match="or")) == 0

    # AND match
    assert len(loader.search(["core", "check"], match="and")) == 1
    assert len(loader.search(["core", "unknown"], match="and")) == 0
