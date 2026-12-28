// One address in front of the local services, like a real Supabase project URL. Prints the public key.
import { createHmac } from "node:crypto"; import { createServer, request } from "node:http";
const b = (o) => Buffer.from(JSON.stringify(o)).toString("base64url"), head = `${b({ alg: "HS256", typ: "JWT" })}.${b({ role: "anon", iss: "local", iat: 1, exp: 4102444800 })}`;
export const ANON = `${head}.${createHmac("sha256", "local-test-secret-at-least-32-characters-long").update(head).digest("base64url")}`;
const to = { "/auth/v1": 9999, "/rest/v1": 3001, "/storage/v1": 5000 };
const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "*, authorization, apikey, content-type, x-client-info, x-upsert, prefer, accept-profile, content-profile, x-supabase-api-version, cache-control, x-retry-count", "access-control-allow-methods": "*, GET, POST, PUT, PATCH, DELETE", "access-control-expose-headers": "*" };
if (process.argv[2] === "key") console.log(ANON);
else createServer((q, r) => {
  if (q.method === "OPTIONS") return r.writeHead(204, cors).end();
  const p = Object.keys(to).find((k) => q.url.startsWith(k)); if (!p) return r.writeHead(404, cors).end();
  const up = request({ port: to[p], path: q.url.slice(p.length) || "/", method: q.method, headers: { ...q.headers, host: "localhost" } }, (a) => { const h = Object.fromEntries(Object.entries(a.headers).filter(([k]) => !k.startsWith("access-control"))); r.writeHead(a.statusCode, { ...h, ...cors }); a.pipe(r); });
  up.on("error", () => r.writeHead(502, cors).end()); q.pipe(up);
}).listen(8000);
