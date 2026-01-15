---
tags: [gotcha, mistake, edge-case, bug, warning]
summary: Mistakes and edge cases to avoid
relevantTo: [error, bug, fix, issue, problem]
importance: 0.9
relatedFiles: []
usageStats:
  loaded: 12
  referenced: 3
  successfulFeatures: 3
---
# Gotchas

Mistakes and edge cases to avoid. These are lessons learned from past issues.

---



#### [Gotcha] TypeScript required --skipLibCheck flag for one file but not others (2026-01-15)
- **Situation:** conversation.ts file needed --skipLibCheck while conversation types didn't
- **Root cause:** The file likely has type dependencies (like node_modules types) that don't pass strict TypeScript checking but are actually correct at runtime. Skipping lib check allows compilation despite type declaration issues.
- **How to avoid:** Code compiles successfully, but type safety is compromised. Hidden type errors could emerge later.