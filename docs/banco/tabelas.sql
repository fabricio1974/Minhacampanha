-- Tabelas da Minha Campanha no projeto oneshot-cartas (já aplicadas, migração campanha_base).
-- Tudo fechado: RLS ligada, sem políticas e sem permissão para anon e authenticated. Só a função `campanha` entra.
create table public.campanha_mestre (id smallint primary key default 1 check (id = 1), sal text not null, hash text not null, voltas integer not null, criado timestamptz not null default now(), mudado timestamptz not null default now());
create table public.campanha_sessoes (ficha text primary key, criada timestamptz not null default now(), uso timestamptz not null default now(), expira timestamptz not null);
create table public.campanha_tentativas (id bigint generated always as identity primary key, origem text not null, quando timestamptz not null default now());
create index campanha_tentativas_quando on public.campanha_tentativas (quando desc);
create table public.campanha_mundo (id text primary key, rev bigint not null default 1, doc jsonb not null, atualizado timestamptz not null default now());
create table public.campanha_versoes (id bigint generated always as identity primary key, mundo text not null, rev bigint not null, doc jsonb not null, criada timestamptz not null default now());
create index campanha_versoes_mundo on public.campanha_versoes (mundo, criada desc);
create table public.campanha_arquivos (id text primary key, tipo text not null check (tipo in ('imagem', 'audio')), nome text, mime text not null, bytes bigint not null default 0, caminho text not null, criado timestamptz not null default now());

alter table public.campanha_mestre enable row level security;
alter table public.campanha_sessoes enable row level security;
alter table public.campanha_tentativas enable row level security;
alter table public.campanha_mundo enable row level security;
alter table public.campanha_versoes enable row level security;
alter table public.campanha_arquivos enable row level security;
revoke all on public.campanha_mestre, public.campanha_sessoes, public.campanha_tentativas, public.campanha_mundo, public.campanha_versoes, public.campanha_arquivos from anon, authenticated;

-- grava só se ninguém gravou antes; guarda uma versão a cada 10 minutos, no máximo 60
create function public.campanha_gravar(p_id text, p_rev bigint, p_doc jsonb) returns table (ok boolean, rev bigint)
language plpgsql security invoker set search_path = '' as $$
declare v_rev bigint; v_doc jsonb;
begin
  select m.rev, m.doc into v_rev, v_doc from public.campanha_mundo m where m.id = p_id for update;
  if v_rev is null then
    insert into public.campanha_mundo (id, rev, doc) values (p_id, 1, p_doc) on conflict (id) do nothing;
    if found then return query select true, 1::bigint; else return query select false, 0::bigint; end if; return;
  end if;
  if v_rev <> p_rev then return query select false, v_rev; return; end if;
  if not exists (select 1 from public.campanha_versoes v where v.mundo = p_id and v.criada > now() - interval '10 minutes') then
    insert into public.campanha_versoes (mundo, rev, doc) values (p_id, v_rev, v_doc);
    delete from public.campanha_versoes v where v.mundo = p_id and v.id not in (select w.id from public.campanha_versoes w where w.mundo = p_id order by w.criada desc limit 60);
  end if;
  update public.campanha_mundo m set rev = v_rev + 1, doc = p_doc, atualizado = now() where m.id = p_id;
  return query select true, v_rev + 1;
end $$;
revoke all on function public.campanha_gravar(text, bigint, jsonb) from public, anon, authenticated;
grant execute on function public.campanha_gravar(text, bigint, jsonb) to service_role;

-- balde privado `campanha`, 50 MB por arquivo, só imagem e áudio
