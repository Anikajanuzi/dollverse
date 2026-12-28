-- Dollverse: every row belongs to exactly one player, enforced by row-level security.
-- Safe to run more than once: it never deletes saved data.
create table if not exists public.profiles (
  user_id uuid primary key default auth.uid() references auth.users on delete cascade,
  settings jsonb not null default '{}', last_universe text, created_at timestamptz not null default now()
);
create table if not exists public.characters (
  user_id uuid not null default auth.uid() references auth.users on delete cascade, id text not null,
  name text not null check (char_length(name) between 1 and 40), home_universe text not null,
  data jsonb not null, updated_at timestamptz not null, deleted_at timestamptz, primary key (user_id, id)
);
create table if not exists public.saved_outfits (
  user_id uuid not null default auth.uid() references auth.users on delete cascade, id text not null,
  universe text not null, name text not null check (char_length(name) between 1 and 60),
  data jsonb not null, updated_at timestamptz not null, deleted_at timestamptz, primary key (user_id, id)
);
create index if not exists saved_outfits_by_universe on public.saved_outfits (user_id, universe) where deleted_at is null;
create table if not exists public.universe_progress (
  user_id uuid not null default auth.uid() references auth.users on delete cascade, universe text not null,
  data jsonb not null, updated_at timestamptz not null, primary key (user_id, universe)
);
create table if not exists public.photos (
  user_id uuid not null default auth.uid() references auth.users on delete cascade, id text not null,
  universe text not null, character_name text not null default '', caption text not null default '' check (char_length(caption) <= 120),
  path text not null, updated_at timestamptz not null, deleted_at timestamptz, primary key (user_id, id),
  check (path = user_id::text || '/' || id || '.jpg')
);
-- Reserved for photographed real-life clothes. Not used by the game yet (see docs/STATUS.md).
create table if not exists public.closet_uploads (
  user_id uuid not null default auth.uid() references auth.users on delete cascade, id uuid not null default gen_random_uuid(),
  photo_path text not null, cutout_path text, category text, palette jsonb, template_id text, geometry_path text,
  adjustments jsonb not null default '{}', status text not null default 'uploaded' check (status in ('uploaded','cut_out','classified','mapped','ready','failed')),
  created_at timestamptz not null default now(), primary key (user_id, id), check (split_part(photo_path, '/', 1) = user_id::text)
);

do $$ declare t text; begin
  foreach t in array array['profiles','characters','saved_outfits','universe_progress','photos','closet_uploads'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('alter table public.%I force row level security', t);
    execute format('revoke all on public.%I from anon', t);
    execute format('grant select, insert, update, delete on public.%I to authenticated', t);
    execute format('drop policy if exists "owner only" on public.%I', t);
    execute format('create policy "owner only" on public.%I for all to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id)', t);
  end loop;
end $$;

-- An older device must never overwrite a newer edit.
create or replace function public.keep_newest() returns trigger language plpgsql set search_path = '' as $$
begin if new.updated_at < old.updated_at then return null; end if; return new; end $$;
create or replace trigger keep_newest before update on public.characters for each row execute function public.keep_newest();
create or replace trigger keep_newest before update on public.saved_outfits for each row execute function public.keep_newest();
create or replace trigger keep_newest before update on public.universe_progress for each row execute function public.keep_newest();

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values
  ('photos', 'photos', false, 5242880, array['image/jpeg']), ('closet', 'closet', false, 10485760, array['image/jpeg','image/png','image/webp'])
on conflict (id) do nothing;
drop policy if exists "own files only" on storage.objects;
create policy "own files only" on storage.objects for all to authenticated
  using (bucket_id in ('photos','closet') and (storage.foldername(name))[1] = (select auth.uid())::text)
  with check (bucket_id in ('photos','closet') and (storage.foldername(name))[1] = (select auth.uid())::text);
