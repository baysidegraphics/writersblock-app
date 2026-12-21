-- Additive welcome queue. No network calls inside registration transactions.
BEGIN;
SET LOCAL lock_timeout='5s';
CREATE SCHEMA wbs_mail;
REVOKE ALL ON SCHEMA wbs_mail FROM PUBLIC,anon,authenticated,service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA wbs_mail REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
CREATE TABLE wbs_mail.new_registrations (
 owner_id text PRIMARY KEY,
 registered_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE wbs_mail.welcome_messages (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 owner_id text NOT NULL UNIQUE,
 recipient text NOT NULL CHECK(recipient !~ E'[\r\n]'),
 edition text NOT NULL CHECK(edition IN ('trial','developer','studio')),
 trial_expires_at timestamptz,
 state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','sending','accepted','uncertain','suppressed')),
 created_at timestamptz NOT NULL DEFAULT now(),
 claimed_at timestamptz,
 accepted_at timestamptz
);
CREATE TABLE wbs_mail.settings (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 sending_enabled boolean NOT NULL DEFAULT false
);
INSERT INTO wbs_mail.settings(singleton) VALUES(true);
ALTER TABLE wbs_mail.new_registrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE wbs_mail.welcome_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE wbs_mail.settings ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA wbs_mail FROM PUBLIC,anon,authenticated,service_role;

CREATE FUNCTION wbs_mail.eligible_welcome(p_owner text) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path='' AS $$
 SELECT jsonb_build_object('owner_id',u.id::text,'recipient',lower(btrim(a.email)),
   'edition',CASE WHEN u.is_active AND u.plan_tier IN ('developer','studio') THEN u.plan_tier ELSE 'trial' END,
   'trial_expires_at',CASE WHEN NOT u.is_active THEN u.demo_expires_at END)
 FROM public.writersblock_users u
 JOIN wbs_mail.new_registrations n ON n.owner_id=u.id::text
 JOIN wbs_security.account_links l ON l.legacy_owner_id=u.id::text AND l.active
 JOIN auth.users a ON a.id=l.auth_subject
 WHERE u.id::text=p_owner AND a.email_confirmed_at IS NOT NULL
 AND (a.banned_until IS NULL OR a.banned_until<=now())
 AND lower(btrim(a.email))=lower(btrim(u.email))
 AND a.email !~ E'[\r\n]' AND position('@' IN a.email)>1
 AND ((u.is_active AND u.plan_tier IN ('developer','studio'))
   OR (NOT coalesce(u.is_active,false) AND u.demo_active AND u.demo_expires_at>now()))
 LIMIT 1
$$;

CREATE FUNCTION wbs_mail.queue_welcome(p_owner text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE eligible jsonb;
BEGIN
 eligible:=wbs_mail.eligible_welcome(p_owner);
 IF eligible IS NULL THEN RETURN; END IF;
 INSERT INTO wbs_mail.welcome_messages(owner_id,recipient,edition,trial_expires_at)
 VALUES(p_owner,eligible->>'recipient',eligible->>'edition',(eligible->>'trial_expires_at')::timestamptz)
 ON CONFLICT(owner_id) DO NOTHING;
END $$;

CREATE FUNCTION wbs_mail.registration_changed() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF TG_TABLE_SCHEMA='public' THEN
   IF TG_OP='INSERT' THEN
     INSERT INTO wbs_mail.new_registrations(owner_id) VALUES(NEW.id::text) ON CONFLICT DO NOTHING;
   END IF;
   PERFORM wbs_mail.queue_welcome(NEW.id::text);
 ELSE
   PERFORM wbs_mail.queue_welcome(NEW.legacy_owner_id);
 END IF;
 RETURN NEW;
EXCEPTION WHEN OTHERS THEN
 -- No addresses, secrets or server errors are included in registration logs.
 RAISE LOG 'WBS_WELCOME_QUEUE_FAILED SQLSTATE=%',SQLSTATE;
 RETURN NEW;
END $$;

CREATE TRIGGER wbs_welcome_new_registration AFTER INSERT ON public.writersblock_users
 FOR EACH ROW EXECUTE FUNCTION wbs_mail.registration_changed();
CREATE TRIGGER wbs_welcome_membership_changed AFTER UPDATE OF email,email_verified,is_active,plan_tier,demo_active,demo_expires_at ON public.writersblock_users
 FOR EACH ROW EXECUTE FUNCTION wbs_mail.registration_changed();
CREATE TRIGGER wbs_welcome_account_linked AFTER INSERT OR UPDATE OF active,legacy_owner_id ON wbs_security.account_links
 FOR EACH ROW EXECUTE FUNCTION wbs_mail.registration_changed();

CREATE FUNCTION public.wbs_welcome_email_queue(p_op text,p_args jsonb DEFAULT '{}'::jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE item wbs_mail.welcome_messages; eligible jsonb;
BEGIN
 IF p_op='status' THEN
   RETURN jsonb_build_object('sending_enabled',(SELECT sending_enabled FROM wbs_mail.settings WHERE singleton));
 END IF;
 IF p_op='claim' THEN
   IF NOT (SELECT sending_enabled FROM wbs_mail.settings WHERE singleton) THEN RETURN NULL; END IF;
   UPDATE wbs_mail.welcome_messages SET state='uncertain'
     WHERE state='sending' AND claimed_at<now()-interval '10 minutes';
   SELECT * INTO item FROM wbs_mail.welcome_messages WHERE state='pending' ORDER BY created_at,id FOR UPDATE SKIP LOCKED LIMIT 1;
   IF NOT FOUND THEN RETURN NULL; END IF;
   eligible:=wbs_mail.eligible_welcome(item.owner_id);
   IF eligible IS NULL THEN
     UPDATE wbs_mail.welcome_messages SET state='suppressed' WHERE id=item.id;
     RETURN NULL;
   END IF;
   UPDATE wbs_mail.welcome_messages SET state='sending',claimed_at=now(),recipient=eligible->>'recipient',
     edition=eligible->>'edition',trial_expires_at=(eligible->>'trial_expires_at')::timestamptz WHERE id=item.id;
   RETURN eligible||jsonb_build_object('id',item.id,'template_version','welcome-20261221-v1');
 END IF;
 IF p_op='result' AND p_args->>'state' IN ('accepted','uncertain') THEN
   UPDATE wbs_mail.welcome_messages SET state=p_args->>'state',
     accepted_at=CASE WHEN p_args->>'state'='accepted' THEN now() END
     WHERE id=(p_args->>'id')::uuid AND state='sending';
   RETURN jsonb_build_object('recorded',FOUND);
 END IF;
 RAISE EXCEPTION 'WELCOME_OPERATION_DENIED';
END $$;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA wbs_mail FROM PUBLIC,anon,authenticated,service_role;
REVOKE ALL ON FUNCTION public.wbs_welcome_email_queue(text,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.wbs_welcome_email_queue(text,jsonb) TO service_role;

-- Scheduled delivery uses its own limited credential; never expose the service key.
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM vault.secrets WHERE name='wbs_welcome_email_job_token') THEN
   PERFORM vault.create_secret(gen_random_uuid()::text||gen_random_uuid()::text,
     'wbs_welcome_email_job_token','Limited WBS welcome email worker credential');
 END IF;
END $$;
CREATE FUNCTION public.wbs_welcome_email_worker(p_token text,p_op text,p_args jsonb DEFAULT '{}'::jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF p_token IS NULL OR NOT EXISTS(SELECT 1 FROM vault.decrypted_secrets
   WHERE name='wbs_welcome_email_job_token' AND decrypted_secret=p_token) THEN
   RAISE EXCEPTION 'WELCOME_WORKER_DENIED';
 END IF;
 RETURN public.wbs_welcome_email_queue(p_op,p_args);
END $$;
REVOKE ALL ON FUNCTION public.wbs_welcome_email_worker(text,text,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.wbs_welcome_email_worker(text,text,jsonb) TO service_role;
COMMIT;
