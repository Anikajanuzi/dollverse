# Dollverse

A 3D dress-up game for the browser, in the spirit of 2000s animated doll films and fashion games.

```
npm install
npm run dev        # http://localhost:3000
npm test           # rules, saving, content checks
npm run build && npm run test:e2e
```

It runs without an account system; progress is then saved in the browser. `.env.production` holds the live Supabase project's address and publishable key, both public by design. For another project, run `supabase/migrations/0001_dollverse.sql` in its SQL editor and change those two values; for local work, copy `.env.example` to `.env.local`.

To deploy, import the repository in Vercel and keep every setting as offered. Then put the site's address in Supabase under Authentication, URL Configuration, Site URL, so confirmation emails lead back to the game.

Privacy tests need Docker: `bash tests/backend/up.sh`, `node tests/backend/gateway.mjs &`, `BACKEND=1 npm test`.

- [Technical plan](docs/PLAN.md)
- [Adding clothes, pets and places](docs/ADDING.md)
- [What works and what does not](docs/STATUS.md)
- [Assets and licences](docs/ASSETS.md)
