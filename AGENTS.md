# Documentation Index

## Documentation Structure Overview

All project documentation is located inside the `specs/` directory.

### Constitution Documents (never change)

*   **`specs/prd.md`**: Product Requirements Document (PRD). High-level goals, target audience, and key product requirements.
*   **`specs/architecture.md`**: Architecture definitions. Documents the technical design, system components, and infrastructure considerations.
*   **`specs/non-functional.md`**: Non-functional Requirements. Covers performance, security, reliability, maintainability, and other quality attributes.
*   **`specs/test-strategy.md`**: Testing Strategy. Describes the methodologies and approaches that will be used for testing the application.

### Live Documents (new features and decisions)

*   **`specs/adrs/`**: Directory for Architecture Decision Records.
*   **`specs/features/`**: Directory for feature-specific specifications and design documents.
*   **`specs/lessons/`**: Directory for documenting lessons learned.

## Implementation Roots

*   **`src/`**: Contains the Python reference implementation for the MCP Lazy Context Server.
    *   **⚠️ IMPORTANT FOR AI AGENTS**: Before making changes to the Python code, you **must** strictly refer to **`src/AGENTS.md`**. This inner guide describes the specific architecture boundaries (like the strict separation between `domain/` and `server/`), the constraints for reading content from `/content/`, and the guidelines for maintaining performance and error control without crashing the application.
    *   **Setup Context**: Uses the Model Context Protocol official package, `pydantic` for models, `python-frontmatter` for raw `.md` markdown string isolation and `FastAPI` (serving via `SseServerTransport`) for HTTP connections.
    *   **Testing**: Done via `pytest` located in `src/tests/` evaluating standard behaviours required by the `specs/`.
