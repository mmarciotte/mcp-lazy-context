# Non-Functional Requirements: MCP Lazy Context Server

**Version**: 1.0  
**Date**: 2026-03-22  
**Status**: Draft

## Overview

This document defines the non-functional requirements for the MCP Lazy Context Server, including quality, reliability, performance, observability, and security expectations.

These requirements are implementation-agnostic and apply regardless of the language or framework used.

## Quality Goals

- The server must be understandable and maintainable by a small engineering team
- The implementation must favor clarity and predictability over abstraction-heavy design
- The codebase must be structured so content loading, MCP tool handling, resource handling, and transport behavior can be tested independently

## Reliability

### Startup Behavior

- The server must fail fast when required runtime configuration is invalid
- The server must not fail startup because of a single invalid content file
- Invalid content files must be skipped and logged with enough detail to identify the file and reason
- A healthy startup must load all valid content before the server begins accepting requests

### Runtime Stability

- A failed request must not crash the process
- A malformed MCP request must result in an explicit protocol-level error response
- A missing content item must result in an explicit `not found` error response
- A failure in one HTTP session must not corrupt or terminate other active sessions

## Performance

### Startup Targets

- Startup should complete in less than 2 seconds for a typical local repository size
- Startup should remain acceptable for repositories containing at least 500 content files

### Request Targets

- Search and get operations should normally complete in less than 200 ms after startup for in-memory content
- Health checks should normally complete in less than 50 ms

### Resource Usage

- Content should be loaded into memory once at startup
- Request handling should avoid repeated disk reads for already loaded content
- The implementation should avoid unbounded in-memory growth per request or per session

## Scalability

- The server must support multiple concurrent MCP sessions in HTTP mode
- The architecture must avoid shared mutable state that can corrupt cross-session behavior
- The implementation should remain responsive during concurrent reads of already loaded content

## Observability

### Logging

The server must produce logs for at least:

- startup begin and startup success
- content loading summary
- skipped content files with reason
- transport mode selection
- request handling errors
- session creation and termination in HTTP mode

Logging requirements:

- Logs must be structured or consistently machine-parseable
- Logs must not include full content bodies by default
- Logs must not expose secrets, credentials, or sensitive headers

### Health

- `GET /health` must return success only when the process is running and initialization completed successfully
- If the server has not completed initialization, the health endpoint must not report success

## Security

### Input Handling

- All external inputs must be validated before use
- Invalid frontmatter types must be rejected
- MCP tool inputs must be validated against the documented schemas
- Resource URIs and content IDs must be validated to prevent path traversal or directory escape

### Filesystem Safety

- The server must only load content from the configured repository `content/` tree
- File resolution must prevent traversal outside the expected directory
- Symlink handling must be explicit; if symlinks are allowed, they must still resolve inside the permitted content root

### HTTP Security

- The server must apply reasonable request body size limits
- The server must apply reasonable request timeouts
- The server must return safe error responses without leaking stack traces in production-facing modes
- CORS behavior must follow the approved policy:
  - `CORS_ORIGIN=*` allows any origin without credentials
  - explicit origin lists enable credentials

### Session Safety

- HTTP sessions must be isolated from one another
- Session identifiers must not be guessable if the transport implementation generates them
- Session cleanup must release resources when sessions are terminated or expired

### Dependency and Supply Chain Hygiene

- Dependencies must be minimized
- Dependency versions must be pinned or otherwise made reproducible for builds
- The project should include dependency vulnerability scanning in CI
- Release artifacts should be traceable to a specific version or commit

## Maintainability

- Core content-loading logic must be shared across skills, rules, and agents
- Transport-specific code must be kept separate from content domain logic
- Behavior must be defined by tests, not only by documentation
- The implementation should be easy to port between languages without changing core behavior

## Production Readiness Criteria

The server is considered production-ready only when all of the following are true:

- The documented functional behavior in the PRD is implemented
- The architecture constraints are satisfied
- Automated tests cover unit, integration, and transport-level behavior
- Error handling is explicit and deterministic
- Logging and health checks are implemented
- Security controls for validation, filesystem boundaries, and HTTP safety are in place
- CI validates build, tests, and dependency hygiene on every change

## Out of Scope

This document does not define:

- language-specific implementation details
- infrastructure platform choices
- authentication or authorization for upstream consumers
- organization-specific compliance controls beyond general secure engineering hygiene
