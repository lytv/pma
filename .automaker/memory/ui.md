---
tags: [ui]
summary: ui implementation decisions and patterns
relevantTo: [ui]
importance: 0.7
relatedFiles: []
usageStats:
  loaded: 0
  referenced: 0
  successfulFeatures: 0
---
# ui

#### [Gotcha] Next.js App Router requires specific file structure and naming for routes to be accessible (2026-01-15)
- **Situation:** Auth pages were implemented but returned 404s despite being in correct folder structure
- **Root cause:** Next.js App Router requires exact folder hierarchy matching URL path (/auth/login = app/auth/login/page.tsx). Missing files or wrong naming breaks routing
- **How to avoid:** App Router has stricter conventions but better performance and built-in features

#### [Pattern] React Context for authentication state management instead of Redux/Zustand (2026-01-15)
- **Problem solved:** Frontend needed to track user login status across components for showing/hiding auth UI
- **Why this works:** Context is sufficient for simple auth state (user object, isAuthenticated boolean). No need for complex state management libraries. Redux would be overkill for this use case
- **Trade-offs:** Context is simpler but requires careful performance optimization (useMemo) to avoid unnecessary re-renders