# Netlify Deployment Plan - Full Rewrite (Approved)
Current Progress: Step 1/12 ✅

## Phase 1: Environment Setup
- [x] 1. Update TODO.md with deployment plan
- [x] 2. Install Node.js/npm (winget install nodejs) - v25.8.2 / npm v11.11.1
- [x] 3. Install Netlify CLI (npm i -g netlify-cli) - v24.8.1 (direct exec)
- [x] 4. Create netlify.toml config
- [ ] 5. Init Netlify (netlify init --link github repo)

## Phase 2: Database (FaunaDB)
- [ ] 6. Create FaunaDB instance (netlify addons:create faunadb)
- [ ] 7. Export SQLite data → JSON seed
- [ ] 8. Create fauna schema/queries (netlify/functions/fauna.js)

## Phase 3: Netlify Functions (JS Rewrite)
- [ ] 9. package.json + deps (faunadb, bcryptjs, crypto)
- [ ] 10. Rewrite routes: auth.js, transactions.js, dashboard.js, budget.js
- [ ] 11. AI: netlify/functions/ai-categorizer.js (JS rules)

## Phase 4: Frontend Build & Deploy
- [ ] 12. Vite build: templates/frontend → dist/
- [ ] 13. netlify dev (local test)
- [ ] 14. netlify deploy --prod
- [ ] 15. Update README with live URL

**Next Step:** `netlify init` (Step 5) - Run in new CMD: "C:/Users/VICTOR SHITTU/AppData/Roaming/npm/netlify.cmd" init
**Status:** Steps 1-4 complete, CLI ready (direct path exec).

