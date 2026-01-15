---
tags: [architecture]
summary: architecture implementation decisions and patterns
relevantTo: [architecture]
importance: 0.7
relatedFiles: []
usageStats:
  loaded: 0
  referenced: 0
  successfulFeatures: 0
---
# architecture

#### [Gotcha] Python required manual sys.path manipulation for imports to work (2026-01-15)
- **Situation:** Import verification script added sys.path.insert(0, '/Users/mac/tools/pma/backend') before importing
- **Root cause:** The project structure doesn't follow Python's standard module resolution (no __init__.py at proper levels, or imports from wrong directory). sys.path fix is a workaround for non-standard layout.
- **How to avoid:** Imports work immediately without restructuring, but code isn't portable and violates Python packaging conventions. Makes the code harder to distribute as a package.

### Consistent file organization with backend/, frontend/, and top-level tests/ directories (2026-01-15)
- **Context:** Test files moved from backend/tests/ to top-level tests/, showing a tri-layer structure
- **Why:** Separates concerns: backend/ contains Python API, frontend/ contains TypeScript/React, tests/ contains language-agnostic E2E tests. Allows independent development and deployment of each layer.
- **Rejected:** Keeping tests in each component directory (backend/tests/, frontend/tests/) - would make cross-layer testing harder and mix E2E with unit tests
- **Trade-offs:** Clear separation of concerns, but requires understanding the three-layer structure. Cross-layer imports need careful path management.
- **Breaking if changed:** Moving tests back into backend/ would require Playwright config changes and break the current testing pattern

#### [Gotcha] FastAPI routers must be explicitly included in main.py or endpoints return 404 despite being implemented (2026-01-15)
- **Situation:** Auth endpoints were fully implemented in backend/api/v1/auth.py but returned 404s because the router wasn't registered in main.py
- **Root cause:** FastAPI requires explicit router registration with app.include_router(). Without this, the routes exist in code but aren't attached to the application instance
- **How to avoid:** Explicit registration adds minor boilerplate but provides clarity and prevents accidental route exposure

#### [Pattern] FastAPI dependency injection for authentication using HTTPBearer() and get_current_user (2026-01-15)
- **Problem solved:** Need to protect routes while keeping auth logic reusable and testable
- **Why this works:** FastAPI's dependency injection system allows marking protected routes with Depends(auth_bearer). Each protected endpoint gets current user without duplicating auth logic
- **Trade-offs:** Adds slight complexity to route definitions but eliminates auth code duplication and makes testing easier