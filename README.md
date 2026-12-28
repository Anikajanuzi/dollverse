# Dollverse

A 3D dress-up game for the browser, in the spirit of 2000s animated doll films and fashion games.

```
npm install
npm run dev        # http://localhost:3000
npm test           # rules, saving, content checks
npm run build && npm run test:e2e
```

It runs without an account system; progress is then saved in the browser. To turn accounts on, create a Supabase project, run `supabase/migrations/0001_dollverse.sql` in its SQL editor, and copy `.env.example` to `.env.local` with the project's address and public key.

Privacy tests need Docker: `bash tests/backend/up.sh`, `node tests/backend/gateway.mjs &`, `BACKEND=1 npm test`.

- [Technical plan](docs/PLAN.md)
- [What works and what does not](docs/STATUS.md)
- [Assets and licences](docs/ASSETS.md)
