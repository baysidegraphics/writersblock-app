-- STAGING ONLY: transactional trial enforcement; apply before the app candidate.
-- Does not change Auth, Stripe, owner mappings, existing RLS or paid rows.
begin;
create table if not exists wbs_security.trial_project_claims (
  owner_id text primary key,
  project_id uuid unique not null,
  claimed_at timestamptz not null default now()
);
revoke all on wbs_security.trial_project_claims from public,anon,authenticated;

create or replace function wbs_security.is_paid_account(account jsonb) returns boolean
language sql immutable set search_path='' as $$
 select (not account ? 'email_verified' or coalesce((account->>'email_verified')::boolean,false))
 and (not account ? 'license_active' or coalesce((account->>'license_active')::boolean,false))
 and (account->>'license_status' is null or lower(btrim(account->>'license_status')) in ('active','licensed','paid','permanent','lifetime'))
 and (account->>'purchase_status' is null or lower(btrim(account->>'purchase_status')) in ('paid','complete','completed','active'))
 and (account ? 'license_active' or account->>'license_status' is not null or account->>'purchase_status' is not null or coalesce((account->>'is_active')::boolean,false))
$$;

create or replace function wbs_security.validate_trial_snapshot(payload jsonb) returns void
language plpgsql set search_path='' as $$
begin
 if jsonb_typeof(payload)<>'object' or payload is null
 or coalesce(payload->>'active_format_id','') not in ('short_story','novel_prose_novella','poetry','screenplay','stage_play','youtube_shorts','audiobook','childrens_picture_book','podcast_script','biography_memoir','childrens_interactive_educational')
 or coalesce(payload->>'project_stage','Intake') not in ('Intake','Sandbox','Plot Architect','Drafting','Drafting Engine','Isolation Guardrail','Revision Engine','Rewrite Engine')
 or coalesce((payload->>'export_view')::boolean,false)
 or coalesce(payload->>'imported_source_text','')<>''
 or coalesce(payload->>'version_source_mode','') in ('Replacement Draft / Manuscript','Existing Draft / Manuscript')
 or coalesce(payload->>'starting_source_mode','') in ('Replacement Draft / Manuscript','Existing Draft / Manuscript')
 or coalesce(payload->>'current_manuscript_save_status','')='FINAL'
 or coalesce(payload->>'final_output_text','')<>'' then
   raise exception 'Trial Access Blocked: imports, additional revisions and Stages 5–6 require full registration' using errcode='42501';
 end if;
end $$;

-- Claim existing single trial projects without modifying their writing.
do $$
begin
 if exists(select 1 from public.writersblock_projects p join public.writersblock_users u on u.id::text=p.user_id::text
   where to_jsonb(u)->>'demo_expires_at' is not null and not wbs_security.is_paid_account(to_jsonb(u))
   group by p.user_id having count(*)>1) then
   raise exception 'Trial migration requires review: an existing trial owns multiple projects. No data changed.';
 end if;
 if exists(select 1 from public.writersblock_project_drafts d join public.writersblock_users u on u.id::text=d.user_id::text
   where d.draft_type='project_session' and to_jsonb(u)->>'demo_expires_at' is not null and not wbs_security.is_paid_account(to_jsonb(u))
   group by d.user_id having count(*)>1 or bool_or(d.version_number is distinct from 1)) then
   raise exception 'Trial migration requires review: legacy trial revisions need preservation review. No data changed.';
 end if;
end $$;
insert into wbs_security.trial_project_claims(owner_id,project_id)
select p.user_id::text,p.id from public.writersblock_projects p join public.writersblock_users u on u.id::text=p.user_id::text
where to_jsonb(u)->>'demo_expires_at' is not null and not wbs_security.is_paid_account(to_jsonb(u))
on conflict(owner_id) do nothing;

create or replace function wbs_security.enforce_trial_write() returns trigger
language plpgsql security definer set search_path='' as $$
declare owner text; account jsonb; project uuid; payload jsonb;
begin
 owner=case when TG_OP='DELETE' then OLD.user_id::text else NEW.user_id::text end;
 select to_jsonb(u) into account from public.writersblock_users u where u.id::text=owner;
 if wbs_security.is_paid_account(account) then
   if TG_OP='DELETE' then return OLD; else return NEW; end if;
 end if;
 if account->>'demo_expires_at' is null then
   if TG_OP='DELETE' then return OLD; else return NEW; end if;
 end if;
 -- Never trust a draft's demo/paid flags; use the protected real account.
 if public.wbs_current_owner_id() is distinct from owner then
   raise exception 'Authenticated owner mismatch' using errcode='42501';
 end if;
 if not coalesce((account->>'demo_active')::boolean,false)
    or (account->>'demo_expires_at')::timestamptz<=clock_timestamp() then
   raise exception 'Trial Access Blocked: trial expired; saved project preserved for upgrade' using errcode='42501';
 end if;
 perform pg_advisory_xact_lock(hashtextextended(owner,20261209));
 if TG_OP='DELETE' then
   raise exception 'Trial Access Blocked: trial project cannot be deleted or reset' using errcode='42501';
 end if;
 if TG_OP='UPDATE' and (OLD.user_id::text is distinct from NEW.user_id::text or OLD.id is distinct from NEW.id) then
   raise exception 'Trial Access Blocked: identity is immutable' using errcode='42501';
 end if;
 if TG_TABLE_NAME='writersblock_projects' then
   if TG_OP='INSERT' then
     insert into wbs_security.trial_project_claims(owner_id,project_id) values(owner,NEW.id)
       on conflict(owner_id) do nothing;
   end if;
   if not exists(select 1 from wbs_security.trial_project_claims c where c.owner_id=owner and c.project_id=NEW.id) then
     raise exception 'Trial Access Blocked: only one project per trial account' using errcode='42501';
   end if;
 elsif TG_TABLE_NAME='writersblock_manuscript_versions' then
   raise exception 'Trial Access Blocked: additional manuscript revisions require full registration' using errcode='42501';
 else
   if NEW.draft_type is distinct from 'project_session' or NEW.version_number is distinct from 1 then
     raise exception 'Trial Access Blocked: additional revisions require full registration' using errcode='42501';
   end if;
   if TG_OP='UPDATE' and (OLD.project_id<>NEW.project_id or OLD.draft_type<>NEW.draft_type or OLD.version_number<>NEW.version_number) then
     raise exception 'Trial Access Blocked: revision identity is immutable' using errcode='42501';
   end if;
   if not exists(select 1 from wbs_security.trial_project_claims c where c.owner_id=owner and c.project_id=NEW.project_id)
      or (TG_OP='INSERT' and exists(select 1 from public.writersblock_project_drafts d where d.project_id=NEW.project_id and d.draft_type='project_session')) then
     raise exception 'Trial Access Blocked: only one working revision is permitted' using errcode='42501';
   end if;
   payload=NEW.draft_content::jsonb;
   perform wbs_security.validate_trial_snapshot(payload);
   if payload->>'current_project_id' is distinct from NEW.project_id::text then
     raise exception 'Trial Access Blocked: snapshot project identity mismatch' using errcode='42501';
   end if;
   if TG_OP='UPDATE' and (OLD.draft_content::jsonb->>'active_format_id') is distinct from payload->>'active_format_id' then
     raise exception 'Trial Access Blocked: format adaptations require an additional revision' using errcode='42501';
   end if;
 end if;
 return NEW;
end $$;

do $$
declare t text;
begin
 foreach t in array array['writersblock_projects','writersblock_project_drafts','writersblock_manuscript_versions'] loop
   execute format('create trigger wbs_trial_write_guard before insert or update or delete on public.%I for each row execute function wbs_security.enforce_trial_write()',t);
 end loop;
end $$;

create function public.wbs_trial_save_checkpoint(target_project text,target_revision text,expected_content text,new_content text)
returns setof public.writersblock_project_drafts
language plpgsql security definer set search_path=pg_catalog,public as $$
declare owner text; account jsonb; existing public.writersblock_project_drafts;
begin
 owner=public.wbs_current_owner_id();
 select to_jsonb(u) into account from public.writersblock_users u where u.id::text=owner;
 if owner is null or wbs_security.is_paid_account(account) or account->>'demo_expires_at' is null then
   raise exception 'Trial checkpoint requires an authenticated trial account' using errcode='42501';
 end if;
 perform pg_advisory_xact_lock(hashtextextended(owner,20261209));
 if not exists(select 1 from public.writersblock_projects p where p.id::text=target_project and p.user_id::text=owner) then
   raise exception 'Authenticated project ownership mismatch' using errcode='42501';
 end if;
 select * into existing from public.writersblock_project_drafts d where d.project_id::text=target_project and d.user_id::text=owner and d.draft_type='project_session';
 if found then
   if existing.id::text is distinct from target_revision or existing.draft_content::jsonb is distinct from expected_content::jsonb then
     raise exception 'Trial checkpoint changed in another session. Reload before saving.' using errcode='40001';
   end if;
   return query update public.writersblock_project_drafts set draft_content=new_content
     where id=existing.id and user_id::text=owner returning *;
 else
   if target_revision is not null then raise exception 'Trial checkpoint is missing; reload before saving.'; end if;
   return query insert into public.writersblock_project_drafts(project_id,user_id,draft_title,draft_type,draft_content,version_number)
     select p.id,p.user_id,'Saved Trial Project','project_session',new_content,1 from public.writersblock_projects p
       where p.id::text=target_project and p.user_id::text=owner returning *;
 end if;
end $$;
-- No schema usage grant: private account links and helpers remain private.
-- The definer RPC verifies Auth ownership explicitly for every project and row.
revoke all on function wbs_security.is_paid_account(jsonb) from public,anon;
revoke all on function wbs_security.is_paid_account(jsonb) from authenticated;
revoke all on function wbs_security.validate_trial_snapshot(jsonb) from public,anon;
revoke all on function wbs_security.enforce_trial_write() from public,anon,authenticated;
revoke all on function public.wbs_trial_save_checkpoint(text,text,text,text) from public,anon;
grant execute on function public.wbs_trial_save_checkpoint(text,text,text,text) to authenticated;
commit;
