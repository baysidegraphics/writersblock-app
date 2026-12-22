-- Preserves the original test record in the same private audit row.
-- A retry requires an explicit operator approval; callers cannot grant one.
BEGIN;
ALTER TABLE wbs_mail.owner_test
 ADD COLUMN prior_attempts jsonb NOT NULL DEFAULT '[]'::jsonb,
 ADD COLUMN approved_retry boolean NOT NULL DEFAULT false;
CREATE OR REPLACE FUNCTION public.wbs_welcome_owner_test(p_token text,p_op text,p_args jsonb DEFAULT '{}'::jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE test_id uuid;
BEGIN
 PERFORM public.wbs_welcome_email_worker(p_token,'status');
 IF p_op='claim' THEN
   UPDATE wbs_mail.owner_test SET
     prior_attempts=prior_attempts||jsonb_build_array(jsonb_build_object('id',id,'state',state,'created_at',created_at)),
     id=gen_random_uuid(),state='sending',created_at=now(),approved_retry=false
     WHERE singleton AND approved_retry AND state='uncertain' RETURNING id INTO test_id;
   IF test_id IS NULL THEN
     INSERT INTO wbs_mail.owner_test(singleton,state) VALUES(true,'sending')
       ON CONFLICT(singleton) DO NOTHING RETURNING id INTO test_id;
   END IF;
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
