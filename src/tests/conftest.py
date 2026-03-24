import pytest
import os
from pathlib import Path

@pytest.fixture
def temp_content_dir(tmp_path):
    skills_dir = tmp_path / "skills"
    rules_dir = tmp_path / "rules"
    agents_dir = tmp_path / "agents"
    
    skills_dir.mkdir()
    rules_dir.mkdir()
    agents_dir.mkdir()

    # Valid skill
    (skills_dir / "code-review.md").write_text(
        "---\n"
        "description: How to review code\n"
        "tags: [core, check]\n"
        "---\n"
        "# Code Review\n\n"
        "Do it well.\n",
        encoding="utf-8"
    )

    # Valid rule
    (rules_dir / "python-guidelines.md").write_text(
        "---\n"
        "description: Python rules\n"
        "tags: [python, base]\n"
        "---\n"
        "No level 1 header here.\n",
        encoding="utf-8"
    )

    # Missing description (invalid)
    (skills_dir / "invalid-skill.md").write_text(
        "---\n"
        "tags: [broken]\n"
        "---\n"
        "# Broken\n",
        encoding="utf-8"
    )
    
    # Invalid tags type
    (rules_dir / "bad-tags.md").write_text(
        "---\n"
        "description: bad\n"
        "tags: not-a-list\n"
        "---\n"
        "# Bad\n",
        encoding="utf-8"
    )

    return tmp_path
