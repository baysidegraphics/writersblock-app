-- Deployment proposal: creates a disabled delivery job. No email is sent here.
BEGIN;
SELECT cron.schedule('wbs-welcome-email','* * * * *',$job$
 SELECT net.http_post(
   url:='https://svikvmuuvqpvndsmnutf.supabase.co/functions/v1/wbs-welcome-email',
   headers:=jsonb_build_object('Content-Type','application/json','Authorization','Bearer '||
     (SELECT decrypted_secret FROM vault.decrypted_secrets WHERE name='wbs_welcome_email_job_token')),
   body:='{}'::jsonb,timeout_milliseconds:=45000);
$job$);
SELECT cron.alter_job(jobid,active:=false) FROM cron.job WHERE jobname='wbs-welcome-email';
COMMIT;
