# Test Strategy: MCP Lazy Context Server

**Version**: 1.0  
**Date**: 2026-03-22  
**Status**: Draft

## Overview

This document defines the testing strategy for the MCP Lazy Context Server so the implementation can be considered reliable, safe, and production-ready.

The strategy is implementation-agnostic and focuses on observable behavior.

## Test Objectives

- Verify that all PRD requirements are implemented correctly
- Prevent regressions in content parsing, search, resource access, and transport behavior
- Prove that invalid inputs fail safely
- Validate the server under realistic startup and request conditions

## Test Pyramid

The test suite should include:

- unit tests for isolated domain logic
- integration tests for MCP server behavior
- transport tests for stdio and HTTP behavior
- smoke tests for release confidence

## Unit Tests

### Content Parsing

Must verify:

- valid Markdown files load successfully
- frontmatter is parsed correctly
- `description` is required
- missing `tags` defaults to `["core"]`
- invalid `tags` types cause the file to be skipped
- `id` is derived from filename
- `title` is derived from the first level-1 heading when present
- fallback `title` is derived from `id` when no level-1 heading exists

### Search Behavior

Must verify:

- search without tags returns all items
- search with `tags: []` returns all items
- `or` matching returns items with any matching tag
- `and` matching returns items with all requested tags
- tag matching is case-insensitive
- search results exclude full content bodies

### Get Behavior

Must verify:

- getting an existing item returns the expected item
- getting a missing item returns an explicit `not found` error
- returned content preserves original frontmatter and body formatting at the interface boundary

### Resource Resolution

Must verify:

- valid resource URIs resolve correctly
- invalid resource URIs are rejected
- resource resolution cannot escape the expected content root

## Integration Tests

### MCP Tools

Must verify:

- all six tools are registered
- each search tool returns only items of its own type
- each get tool returns only items of its own type
- schema validation rejects invalid input shapes
- tool errors are explicit and deterministic

### MCP Resources

Must verify:

- resource listing includes skills, rules, and agents
- listed resource names use resolved `title`
- reading a resource returns the original Markdown with frontmatter
- missing resources return explicit `not found` behavior

## HTTP Transport Tests

Must verify:

- `GET /health` reports healthy only after initialization succeeds
- `POST /mcp` initializes a session correctly
- `POST /mcp` with an existing session sends follow-up messages correctly
- `GET /mcp` opens the expected SSE stream behavior
- `DELETE /mcp` terminates the target session
- multiple concurrent sessions remain isolated
- configured CORS behavior matches the approved policy

## stdio Transport Tests

Must verify:

- the server starts correctly in stdio mode
- MCP initialize succeeds over stdio
- tool calls and resource reads work in stdio mode

## Negative and Security Tests

Must verify:

- malformed frontmatter is handled safely
- invalid schema inputs do not crash the process
- path traversal attempts are rejected
- unknown tool names and unknown resource URIs fail safely
- oversized or malformed HTTP requests are rejected safely
- internal errors do not leak stack traces in production-facing responses

## Non-Functional Test Coverage

Should verify:

- startup time remains within target bounds for representative content sets
- search and get latency remain within target bounds after startup
- repeated requests do not trigger repeated disk reads for loaded content
- session creation and teardown do not leak resources over time

## Test Data

The test suite should include fixture sets for:

- valid skills, rules, and agents
- missing `description`
- omitted `tags`
- invalid `tags` type
- files without level-1 headings
- duplicate-looking titles with different IDs
- mixed-case tags
- malformed resource URIs

## Release Gates

Before a release, all of the following should pass:

- unit tests
- integration tests
- transport tests
- smoke tests
- linting or equivalent static quality checks
- dependency vulnerability checks

## Suggested CI Workflow

Each pull request should run:

- build or packaging validation
- full automated test suite
- static analysis or linting
- dependency vulnerability scan

Each release candidate should also run:

- smoke tests in stdio mode
- smoke tests in HTTP mode
- verification against representative content fixtures

## Traceability

Each major requirement in the PRD and architecture documents should map to at least one automated test case.

At minimum, trace tests to:

- content model rules
- search behavior
- get behavior
- resource behavior
- transport behavior
- error handling
- CORS policy
- startup-only content loading
