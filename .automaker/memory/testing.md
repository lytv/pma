---
tags: [testing]
summary: testing implementation decisions and patterns
relevantTo: [testing]
importance: 0.7
relatedFiles: []
usageStats:
  loaded: 0
  referenced: 0
  successfulFeatures: 0
---
# testing

### Using Playwright to test backend API endpoints directly on port 8000 instead of testing frontend UI (2026-01-15)
- **Context:** Playwright config was changed from baseURL:3000 (frontend) to baseURL:8000 (backend), and tests were moved to separate directory
- **Why:** Testing API endpoints directly provides faster, more reliable tests than end-to-end browser testing. Bypasses frontend allows focusing on backend functionality and reduces flakiness.
- **Rejected:** Testing through browser UI with port 3000 - rejected because it's slower, more brittle, and tests the wrong layer (frontend+backend vs just backend)
- **Trade-offs:** Faster tests and clearer failure isolation, but doesn't verify actual user flow through browser. Missing frontend integration testing.
- **Breaking if changed:** If reverted to port 3000, tests would fail trying to hit frontend dev server API calls, or tests would need complete rewrite to use browser automation

#### [Pattern] Using language-specific compilers as syntax validators (python -m py_compile, tsc --noEmit) (2026-01-15)
- **Problem solved:** Both Python and TypeScript files were checked using their respective compilers before running any tests
- **Why this works:** Catches syntax errors before runtime, faster than running full test suites, can be used in pre-commit hooks or CI to fail fast
- **Trade-offs:** Very fast feedback on syntax errors, but doesn't catch logic errors, runtime issues, or integration problems

#### [Pattern] Creating temporary test files for verification then immediately removing them (2026-01-15)
- **Problem solved:** Created conversation-memory-verification.spec.ts then removed it with rm command
- **Why this works:** Quick ad-hoc testing without polluting repository. Useful for validating assumptions or testing specific functionality during development without committing test code.
- **Trade-offs:** Fast validation during development, keeps repo clean, but tests aren't preserved for regression testing or documentation

#### [Gotcha] Playwright tests can pass in build verification but still have runtime dependency issues (2026-01-15)
- **Situation:** Tests confirmed page elements exist but application failed at runtime due to missing axios dependency
- **Root cause:** Playwright by default checks element visibility and navigation, not runtime API call failures. Tests passed until actual API calls were made
- **How to avoid:** E2E tests catch real user issues but are slower and can have environmental dependencies