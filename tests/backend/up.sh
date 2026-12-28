#!/usr/bin/env bash
# Starts the same open-source services a Supabase project runs (sign-in, REST, storage) for local tests.
set -euo pipefail; cd "$(dirname "$0")/../.."
N=dv; S=local-test-secret-at-least-32-characters-long; P=postgres://
docker rm -f $N-db $N-auth $N-rest $N-storage >/dev/null 2>&1 || true
docker network create $N >/dev/null 2>&1 || true
docker run -d --name $N-db --network $N -e POSTGRES_PASSWORD=local postgres:17-alpine >/dev/null
until docker exec $N-db psql -U postgres -h 127.0.0.1 -c 'select 1' >/dev/null 2>&1; do sleep 1; done
docker exec -i $N-db psql -q -U postgres -v ON_ERROR_STOP=1 <<'SQL'
create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls;
create role authenticator login password 'local' noinherit; grant anon, authenticated, service_role to authenticator;
create role supabase_auth_admin login password 'local' createrole; create role supabase_storage_admin login password 'local' createrole; grant anon, authenticated, service_role to supabase_storage_admin;
create schema auth authorization supabase_auth_admin; create schema storage authorization supabase_storage_admin; grant create on database postgres to supabase_storage_admin, supabase_auth_admin;
alter role supabase_auth_admin set search_path = auth; alter role supabase_storage_admin set search_path = storage;
grant usage on schema public, auth, storage to anon, authenticated, service_role;
SQL
docker run -d --name $N-auth --network $N -p 9999:9999 -e GOTRUE_API_HOST=0.0.0.0 -e PORT=9999 -e API_EXTERNAL_URL=http://localhost:8000 -e GOTRUE_DB_DRIVER=postgres -e DATABASE_URL="postgres://supabase_auth_admin:local@$N-db/postgres" -e GOTRUE_SITE_URL=http://localhost:3200 -e GOTRUE_JWT_SECRET=$S -e GOTRUE_JWT_AUD=authenticated -e GOTRUE_JWT_DEFAULT_GROUP_NAME=authenticated -e GOTRUE_EXTERNAL_EMAIL_ENABLED=true -e GOTRUE_MAILER_AUTOCONFIRM=true supabase/gotrue:v2.186.0 >/dev/null
docker run -d --name $N-storage --network $N -p 5000:5000 -e AUTH_JWT_SECRET=$S -e PGRST_JWT_SECRET=$S -e ANON_KEY=x -e SERVICE_KEY=x -e DATABASE_URL="postgres://supabase_storage_admin:local@$N-db/postgres" -e DB_INSTALL_ROLES=false -e STORAGE_BACKEND=file -e FILE_STORAGE_BACKEND_PATH=/tmp/store -e FILE_SIZE_LIMIT=52428800 -e TENANT_ID=stub -e REGION=stub -e GLOBAL_S3_BUCKET=stub -e POSTGREST_URL=http://$N-rest:3000 supabase/storage-api:v1.33.0 >/dev/null
for i in $(seq 60); do docker exec $N-db psql -U postgres -tAc "select to_regclass('storage.objects') is not null and to_regclass('auth.users') is not null" | grep -q t && curl -sf localhost:9999/health >/dev/null && curl -sf localhost:5000/status >/dev/null && break; sleep 1; done
docker exec -i $N-db psql -q -U postgres -v ON_ERROR_STOP=1 -c "grant all on all tables in schema storage to anon, authenticated, service_role; grant execute on all functions in schema auth, storage to anon, authenticated, service_role;"
docker exec -i $N-db psql -q -U postgres -v ON_ERROR_STOP=1 < supabase/migrations/0001_dollverse.sql
docker run -d --name $N-rest --network $N -p 3001:3000 -e PGRST_DB_URI="postgres://authenticator:local@$N-db/postgres" -e PGRST_DB_SCHEMAS=public -e PGRST_DB_ANON_ROLE=anon -e PGRST_JWT_SECRET=$S postgrest/postgrest:v14.1 >/dev/null
echo ready
