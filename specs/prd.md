# PRD: MCP Lazy Context Server

**Version**: 1.0  
**Date**: 2026-03-22  
**Status**: Draft

## Overview

A lightweight MCP (Model Context Protocol) server that distributes corporate AI content, including skills, rules, and agents, to AI-powered development tools. Content lives in the same repository as the server.

The system is designed around simplicity:

- One Markdown file per content item
- A single reusable service
- Minimal dependencies

## Goals

- Provide a centralized, version-controlled source of truth for corporate AI content
- Distribute content to any MCP-compatible client such as Claude Code, Cursor, Windsurf, and VS Code
- Keep the content authoring experience as simple as possible: write a `.md` file, push, done
- Keep the server codebase small and easy to maintain

## Non-Goals

- Project initialization or scaffolding
- Template engines or variable substitution
- CLI tools for content management
- Content stored outside the repository

## Content Model

### Design Principle

One `.md` file equals one content item. All metadata lives in YAML frontmatter. There are no separate JSON files, no per-item subdirectories, and no auxiliary files.

The content `id` is derived from the filename without the `.md` extension.

### Content Types

The server exposes three content types. All three share the exact same file format:

```md
---
description: A short description of what this content does
tags: [tag1, tag2]
---

# Title

Body content in markdown...
```

**Required frontmatter fields**

- `description` (`string`): One-line summary used in search results and tool descriptions
- `tags` (`string[]`): Categorization labels for filtering. Defaults to `["core"]` if omitted

**Derived fields**

- `id`: filename without `.md` extension, for example `code-review.md` -> `code-review`
- `title`: derived from the first level-1 Markdown heading (`# Title`) when present; otherwise derived from `id` by capitalizing the first letter and replacing hyphens with spaces, for example `code-review` -> `Code review`

### Skills

**Location**: `content/skills/`

Skills are reusable instructions for specific tasks. They tell the AI agent how to do something.

```text
content/skills/
├── code-review.md
├── debugging.md
├── commit.md
└── pull-request.md
```

Example:

```md
---
description: How to perform thorough code reviews following team standards
tags: [core, quality]
---

# Code Review

When reviewing code, follow these steps:

1. Check for correctness...
2. Verify test coverage...
```

### Rules

**Location**: `content/rules/`

Rules are coding standards, conventions, and constraints. They tell the AI agent what rules to follow.

```text
content/rules/
├── development-principles.md
├── nodejs.md
├── kotlin.md
└── testing.md
```

Example:

```md
---
description: Testing standards and requirements for all projects
tags: [core, quality]
---

# Testing Standards

All code must have automated tests...
```

### Agents

**Location**: `content/agents/`

Agents are full workflow definitions that configure AI behavior for specific roles or tasks.

```text
content/agents/
├── default.md
├── reviewer.md
└── planner.md
```

Example:

```md
---
description: Default agent workflow for all projects
tags: [core, default]
---

# Default Agent

You are a senior software engineer...
```

## Architecture Reference

The system architecture, repository structure, transport design, and implementation constraints are documented in [architecture.md](/Users/matias.marciotte/Dev/mcp-lazy-context/specs/architecture.md).

Production quality, reliability, and security expectations are documented in [non-functional.md](/Users/matias.marciotte/Dev/mcp-lazy-context/specs/non-functional.md).

Verification scope and release test coverage are documented in [test-strategy.md](/Users/matias.marciotte/Dev/mcp-lazy-context/specs/test-strategy.md).

## MCP Tools

There are six tools total, two per content type.

### Search Tools

| Tool | Description |
| --- | --- |
| `search_skills` | Search skills by tags |
| `search_rules` | Search rules by tags |
| `search_agents` | Search agents by tags |

Shared input schema:

```json
{
  "type": "object",
  "properties": {
    "tags": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Tags to filter by. OR logic by default."
    },
    "match": {
      "type": "string",
      "enum": ["or", "and"],
      "description": "Tag matching: 'or' (default) means any tag matches, 'and' means all tags must match"
    }
  }
}
```

Behavior:

- With `tags`, return items matching the tag filter
- Without `tags`, return all items of that type
- With `tags: []`, return all items of that type
- Return `ContentSummary[]` as JSON, without body content

### Get Tools

| Tool | Description |
| --- | --- |
| `get_skill` | Get a skill by ID |
| `get_rule` | Get a rule by ID |
| `get_agent` | Get an agent by ID |

Shared input schema:

```json
{
  "type": "object",
  "properties": {
    "id": {
      "type": "string",
      "description": "Content ID (filename without .md extension)"
    }
  },
  "required": ["id"]
}
```

Behavior:

- Return the full Markdown content, including frontmatter, as a text response
- Return an explicit `not found` error if the `id` does not exist

Response format:

```md
---
description: How to perform code reviews
tags: [core, quality]
---

# Code Review

When reviewing code...
```

## MCP Resources

Each content item is also exposed as an MCP resource for clients that prefer resource-based access.

Resource URI scheme:

- `skills://{id}` for example `skills://code-review`
- `rules://{id}` for example `rules://nodejs`
- `agents://{id}` for example `agents://default`

Behavior:

- `ListResources` returns all items across all types with their URIs, titles, and descriptions
- `ReadResource` returns the full Markdown content with frontmatter, matching the `get_*` tools

## Delivery Requirements

- The server must support stdio transport and Streamable HTTP transport
- The server must expose `/mcp` and `/health` in HTTP mode
- Content must always be loaded from `./content/` relative to the repository root
- Content must be loaded on startup only
- Invalid files must be rejected rather than normalized when required metadata types are incorrect
- The implementation should remain lightweight and easy to maintain
- The implementation should avoid language-specific design choices that make portability harder

## Verification

After implementation, verify the following.

### Automated Validation

Expected results:

- The project builds or packages without errors in the chosen runtime
- All unit tests pass

### Manual Testing: stdio

Start the server in stdio mode with `PORT` unset.

From an MCP client, verify:

- `search_skills()` returns all skill summaries
- `search_skills({ tags: ["core"] })` returns skills tagged `core`
- `get_skill({ id: "code-review" })` returns the full Markdown content
- `search_rules({ tags: ["nodejs"] })` returns rules tagged `nodejs`
- `get_rule({ id: "testing" })` returns the full Markdown content
- `search_agents({ tags: ["default"] })` returns agents tagged `default`
- `get_agent({ id: "default" })` returns the full Markdown content

### Manual Testing: HTTP

Start the server in HTTP mode with `PORT` set.

Verify:

- `GET /health` returns `{ "status": "ok" }`
- `POST /mcp` can initialize a Streamable HTTP MCP session
- `POST /mcp`, `GET /mcp`, and `DELETE /mcp` behave according to the MCP Streamable HTTP contract

### Resources

Verify that:

- Listing resources includes `skills://`, `rules://`, and `agents://` URIs
- Resource names use the resolved `title`
- Reading `skills://code-review` returns the full Markdown content with frontmatter

## Content Authoring Guide

To add new content:

1. Create a file in the appropriate directory, for example `content/skills/my-new-skill.md`
2. Add frontmatter with `description` and optional `tags`
3. Write the body content in Markdown
4. Commit and deploy; the server loads content on startup

Example:

```md
---
description: Brief description of what this skill teaches
tags: [team-name, category]
---

# My New Skill

Instructions and content here...
```

Authoring rules:

- The filename becomes the `id`, so use kebab-case such as `my-skill-name.md`
- `description` is required; files without it are skipped and logged as warnings
- Invalid frontmatter types, such as non-list `tags`, cause the file to be skipped and logged as a warning
- `tags` defaults to `["core"]` when omitted
- The body supports full GitHub-flavored Markdown
- The first `#` heading becomes the preferred title when present
