# Architecture: MCP Lazy Context Server

**Version**: 1.0  
**Date**: 2026-03-22  
**Status**: Draft

## Overview

This document describes the system architecture for the MCP Lazy Context Server. It covers repository structure, core components, startup flow, transport behavior, configuration, and verification from an implementation perspective.

The architecture is intentionally implementation-agnostic so the server can be built in Python or another language without changing the product requirements.

Non-functional expectations are defined in [non-functional.md](/Users/matias.marciotte/Dev/mcp-lazy-context/specs/non-functional.md), and the verification approach is defined in [test-strategy.md](/Users/matias.marciotte/Dev/mcp-lazy-context/specs/test-strategy.md).

## Design Principles

- Keep the system simple to understand and maintain
- Treat Markdown files in the repository as the single source of truth
- Reuse one generic content-loading pattern across all content types
- Keep runtime dependencies minimal
- Prefer portability over language-specific optimizations

## Repository Structure

```text
/
├── content/
│   ├── skills/           # Skill markdown files
│   ├── rules/            # Rule markdown files
│   └── agents/           # Agent markdown files
├── server/               # Server entry point, MCP wiring, transport setup
├── domain/               # Content models and shared logic
├── tests/                # Unit and integration tests
└── container/            # Optional deployment assets
```

Notes:

- `content/` is part of the deployable repository and is always loaded from the repository root
- `server/`, `domain/`, `tests/`, and `container/` are logical areas, not mandatory folder names
- Teams may adapt the internal layout as long as behavior matches this architecture

## Core Domain Model

### ContentItem

- `id`
- `title`
- `description`
- `tags`
- `content`

### ContentSummary

- `id`
- `title`
- `description`
- `tags`

Semantics:

- `content` contains the Markdown body without frontmatter when represented internally
- `id` is derived from the filename without the `.md` extension
- `title` is derived from the first level-1 Markdown heading when present; otherwise it is derived from the `id`

## Core Components

### Reusable Content Loader

The architecture should use one reusable content-loading component for skills, rules, and agents.

Required capabilities:

- Load all `.md` files from a target directory
- Parse frontmatter and body content
- Validate required metadata
- Reject invalid files and log warnings
- Return item summaries without body content
- Return full items by `id`
- Search by tags with `or` and `and` semantics
- Match tags case-insensitively
- Reload content from disk on demand

Instantiation model:

- One instance for `content/skills/`
- One instance for `content/rules/`
- One instance for `content/agents/`

Validation rules:

- `description` is required
- `tags` defaults to `["core"]` when omitted
- Invalid metadata types, such as non-list `tags`, cause the file to be skipped
- The first level-1 heading is the preferred source for `title`

### MCP Server Layer

The server layer is responsible for:

- Creating an MCP server instance with tools and resources enabled
- Loading all content collections at startup
- Registering tool handlers
- Registering resource handlers
- Starting the selected transport

### Transport Layer

The server must support two transport modes:

- stdio transport
- Streamable HTTP transport

Transport selection rule:

- If `PORT` is set, start HTTP mode
- Otherwise, start stdio mode

## Startup Flow

1. Resolve the repository content root at `./content/`
2. Initialize the three content collections: skills, rules, and agents
3. Load all content collections in parallel
4. Register MCP tools
5. Register MCP resources
6. Start stdio or HTTP transport according to configuration

Content loading policy:

- Content is loaded at startup only
- Automatic filesystem watching or hot reload is out of scope

## MCP Tool Architecture

There are six tools total, using a consistent pattern:

- `search_skills`
- `get_skill`
- `search_rules`
- `get_rule`
- `search_agents`
- `get_agent`

Design rules:

- Search tools return summaries only
- Get tools return the original Markdown content with frontmatter intact
- Missing `id` values should produce an explicit `not found` error response
- Search with no tags should return all items for that type
- Search with an empty tags array should also return all items for that type
- Search with tags should apply the requested `or` or `and` semantics

## Resource Architecture

Each content item is exposed as an MCP resource in addition to the tool interface.

URI schemes:

- `skills://{id}`
- `rules://{id}`
- `agents://{id}`

Behavior:

- Resource listing returns all available items across all content types
- Resource names should use the resolved `title`
- Resource reads return the original Markdown file content with frontmatter intact

## HTTP Architecture

### Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` / `GET` / `DELETE` | `/mcp` | Streamable HTTP transport following the MCP specification |
| `GET` | `/health` | Health check endpoint |

### Streamable HTTP Behavior

- `POST /mcp` without `Mcp-Session-Id` and with `initialize` creates a new session
- `POST /mcp` with `Mcp-Session-Id` sends a message to an existing session
- `GET /mcp` with `Mcp-Session-Id` opens an SSE stream for server-initiated messages
- `DELETE /mcp` with `Mcp-Session-Id` terminates a session

Session rule:

- Each session gets its own MCP server instance to avoid transport conflicts

### CORS

- Default behavior allows all origins with `*`
- `CORS_ORIGIN` may be used to configure a comma-separated list of allowed origins
- When specific origins are configured, credentials should be enabled

### Legacy Endpoints

- There is no legacy `/sse` endpoint
- All HTTP communication goes through `/mcp`

## Configuration

| Environment variable | Default | Description |
| --- | --- | --- |
| `PORT` | not set | Enables HTTP mode and selects the listening port |
| `CORS_ORIGIN` | `*` | Allowed CORS origins as a comma-separated list |

Fixed conventions:

- Content is always loaded from `./content/`
- No environment variables or CLI arguments are provided for changing the content location

## Non-Functional Expectations

- Startup should be fast enough for local development workflows
- Content loading should be deterministic and easy to debug
- Invalid files should not crash the server during startup
- The architecture should remain small and understandable for future maintainers

## Verification Strategy

### Automated Validation

- Validate content parsing, metadata handling, and tag filtering with unit tests
- Validate tool behavior and resource behavior with integration tests where practical
- Validate both transport modes before release

### Manual Validation

In stdio mode:

- Confirm all six tools are discoverable and callable
- Confirm search tools return summaries only
- Confirm get tools return raw Markdown with frontmatter

In HTTP mode:

- Confirm `GET /health` returns `{ "status": "ok" }`
- Confirm `/mcp` supports initialize, follow-up messages, SSE reads, and session termination

For resources:

- Confirm resource listing includes all three URI schemes
- Confirm resource reads return the original content
