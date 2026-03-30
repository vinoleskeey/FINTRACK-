# Netlify Deployment (Manual - No CLI Issues)

## Current Status
✅ netlify.toml configured
✅ netlify/functions/ ready (faunadb)
✅ Static frontend ready
✅ TODO.md: Steps 1-4 complete

## Deploy Now (2min)
1. **Zip entire project folder** (exclude .venv, instance/db)
2. Go https://app.netlify.com → **"add new site" → "Deploy manually"**
3. **Drag ZIP** → Deploy
4. **Site URL**: https://[your-site].netlify.app

## Local Test
`npm install` in netlify/functions/
`netlify dev` (CLI fixed)

## Next: Functions Rewrite
Create auth.js, transactions.js (Phase 3)

Live demo ready!
