-- One owner-approved test. It neither enables customer delivery nor creates a user.
BEGIN;
CREATE TABLE wbs_mail.owner_test (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
 state text NOT NULL CHECK(state IN ('sending','accepted','uncertain')),
 created_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE wbs_mail.owner_test ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON wbs_mail.owner_test FROM PUBLIC,anon,authenticated,service_role;
CREATE FUNCTION public.wbs_welcome_owner_test(p_token text,p_op text,p_args jsonb DEFAULT '{}'::jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE test_id uuid;
BEGIN
 PERFORM public.wbs_welcome_email_worker(p_token,'status');
 IF p_op='claim' THEN
   INSERT INTO wbs_mail.owner_test(singleton,state) VALUES(true,'sending')
     ON CONFLICT(singleton) DO NOTHING RETURNING id INTO test_id;
   IF test_id IS NULL THEN RETURN NULL; END IF;
   RETURN jsonb_build_object('id',test_id,'is_test',true,'recipient','dave@baysidegraphics.com',
     'edition','trial','trial_expires_at',now()+interval '7 days');
 END IF;
 IF p_op='result' AND p_args->>'state' IN ('accepted','uncertain') THEN
   UPDATE wbs_mail.owner_test SET state=p_args->>'state'
     WHERE singleton AND id=(p_args->>'id')::uuid AND state='sending';
   RETURN jsonb_build_object('recorded',FOUND);
 END IF;
 RAISE EXCEPTION 'WELCOME_TEST_OPERATION_DENIED';
END $$;
REVOKE ALL ON FUNCTION public.wbs_welcome_owner_test(text,text,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.wbs_welcome_owner_test(text,text,jsonb) TO service_role;
COMMIT;
