-- ============================================================================
--  Bauablaufplan — Tabellen für Supabase
--  Läuft im selben Supabase-Projekt wie Haushaltsbuch und Familienplaner und
--  nutzt deren Haushalt und Mitgliedschaft (public.households,
--  public.household_members, public.is_member). Das Haushaltsbuch-Schema muss
--  also schon eingespielt sein.
--
--  Einmal komplett in den SQL-Editor von Supabase einfügen und „Run“ drücken.
--  Das Skript ist wiederholbar: ein zweiter Lauf richtet keinen Schaden an.
--
--  Eigene Tabellen mit Präfix bau_ — bewusst getrennt von ausbau_gewerke im
--  Haushaltsbuch, damit Löschen/Umbenennen hier dort nichts verändert.
-- ============================================================================

create table if not exists public.bau_gewerke (
  id           uuid primary key,
  household_id uuid not null references public.households(id) on delete cascade,
  name         text not null default '',
  position     integer not null default 0,
  updated_at   timestamptz not null default now()
);

create table if not exists public.bau_aufgaben (
  id           uuid primary key,
  household_id uuid not null references public.households(id) on delete cascade,
  gewerk_id    uuid references public.bau_gewerke(id) on delete cascade,
  title        text not null,
  room         text not null default '',
  who          text not null default 'selbst' check (who in ('selbst','firma')),
  prio         smallint not null default 0,
  notes        text not null default '',
  done         boolean not null default false,
  done_at      timestamptz,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now(),
  created_by   uuid default auth.uid()
);

create index if not exists bau_gewerke_hh_idx  on public.bau_gewerke  (household_id, position);
create index if not exists bau_aufgaben_hh_idx on public.bau_aufgaben (household_id);

-- Dieselbe Regel wie im Haushaltsbuch: nur Mitglieder des Haushalts, sonst leer.
alter table public.bau_gewerke  enable row level security;
alter table public.bau_aufgaben enable row level security;

drop policy if exists bau_gewerke_all on public.bau_gewerke;
create policy bau_gewerke_all on public.bau_gewerke
  for all to authenticated using (public.is_member(household_id)) with check (public.is_member(household_id));

drop policy if exists bau_aufgaben_all on public.bau_aufgaben;
create policy bau_aufgaben_all on public.bau_aufgaben
  for all to authenticated using (public.is_member(household_id)) with check (public.is_member(household_id));

-- Live-Updates: Änderungen am iPhone erscheinen sofort am Rechner und umgekehrt.
do $$
declare t text;
begin
  foreach t in array array['bau_gewerke','bau_aufgaben'] loop
    if not exists (
      select 1 from pg_publication_tables
      where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = t
    ) then
      execute format('alter publication supabase_realtime add table public.%I', t);
    end if;
  end loop;
end $$;

-- ================================ Nachtrag: Reihenfolge (10.12.2026) ======
-- Eigene Reihenfolge der Aufgaben innerhalb eines Gewerks (per Ziehen in der App).
alter table public.bau_aufgaben add column if not exists position integer not null default 0;

-- ================================ Nachtrag: 1.0.2 (10.12.2026) ============
-- Frist, „Wartet auf …“ und die eigene Reihenfolge der Karte „Als Nächstes“.
alter table public.bau_aufgaben add column if not exists due      date;
alter table public.bau_aufgaben add column if not exists waiting  text not null default '';
alter table public.bau_aufgaben add column if not exists next_pos integer not null default 0;

-- ================================ Nachtrag: 1.0.5 (16.12.2026) ============
-- Reiter „Notizen“: schnelle Merk- und Einkaufsliste (z. B. Schrauben, Holzfaserplatten).
create table if not exists public.bau_notizen (
  id           uuid primary key,
  household_id uuid not null references public.households(id) on delete cascade,
  text         text not null default '',
  done         boolean not null default false,
  done_at      timestamptz,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now(),
  created_by   uuid default auth.uid()
);
create index if not exists bau_notizen_hh_idx on public.bau_notizen (household_id);

alter table public.bau_notizen enable row level security;
drop policy if exists bau_notizen_all on public.bau_notizen;
create policy bau_notizen_all on public.bau_notizen
  for all to authenticated using (public.is_member(household_id)) with check (public.is_member(household_id));

do $$
begin
  if not exists (
    select 1 from pg_publication_tables
    where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = 'bau_notizen'
  ) then
    alter publication supabase_realtime add table public.bau_notizen;
  end if;
end $$;

-- ================================ Nachtrag: 1.0.6 (17.12.2026) ============
-- Reiter „Einkauf“: liegt in derselben Tabelle wie die Notizen, unterschieden über „liste“.
alter table public.bau_notizen add column if not exists liste text not null default 'notiz';
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'bau_notizen_liste_chk') then
    alter table public.bau_notizen add constraint bau_notizen_liste_chk check (liste in ('notiz','einkauf'));
  end if;
end $$;
-- Supabase soll die neue Spalte sofort kennen (sonst „schema cache“-Fehler für ein paar Minuten).
notify pgrst, 'reload schema';

-- ================================ Nachtrag: 1.0.9 (18.12.2026) ============
-- Grundriss-Abgleich: Zeichnungen aus dem Grundrissplaner (Reiter „Grundriss“) zwischen Geräten abgleichen.
-- Eine Zeile je Projekt (ganze Zeichnung als JSON). Bilder (Planvorlagen, Fotos) in eigener Tabelle,
-- damit sie nur einmal geladen werden und nicht bei jeder Änderung mitgeschickt werden.
create table if not exists public.bau_grundriss (
  household_id uuid not null references public.households(id) on delete cascade,
  id           text not null,
  name         text not null default '',
  data         jsonb not null,
  updated_at   timestamptz not null default now(),
  updated_by   uuid default auth.uid(),
  primary key (household_id, id)
);
alter table public.bau_grundriss enable row level security;
drop policy if exists bau_grundriss_all on public.bau_grundriss;
create policy bau_grundriss_all on public.bau_grundriss
  for all to authenticated using (public.is_member(household_id)) with check (public.is_member(household_id));

create table if not exists public.bau_grundriss_bilder (
  household_id uuid not null references public.households(id) on delete cascade,
  id           text not null,
  project_id   text not null default '',
  data         text not null,            -- Bild als data:-URL (JPEG)
  created_at   timestamptz not null default now(),
  primary key (household_id, id)
);
alter table public.bau_grundriss_bilder enable row level security;
drop policy if exists bau_grundriss_bilder_all on public.bau_grundriss_bilder;
create policy bau_grundriss_bilder_all on public.bau_grundriss_bilder
  for all to authenticated using (public.is_member(household_id)) with check (public.is_member(household_id));

-- Live-Updates nur für die Zeichnungen (Bilder sind zu groß dafür)
do $$
begin
  if not exists (
    select 1 from pg_publication_tables
    where pubname = 'supabase_realtime' and schemaname = 'public' and tablename = 'bau_grundriss'
  ) then
    alter publication supabase_realtime add table public.bau_grundriss;
  end if;
end $$;
notify pgrst, 'reload schema';
