# Recovered Amazon SES welcome delivery

Activated December 22, 2026 after the owner confirmed receipt of the labelled test and separately approved activation. The welcome worker flag, private sending setting and once-per-minute cron job are enabled. The activated hosted worker returned HTTP 200 with `pending=false` against an empty queue; this activation check sent no message. Existing customers were not backfilled.

Installed December 21, 2026 after explicit owner approval. The first owner test was uncertain. After the owner reported nonreceipt and explicitly approved a new labelled test on December 22, the corrected worker sent it to dave@baysidegraphics.com; SES accepted it and the owner supplied inbox evidence confirming receipt before activation.

The original uncertain attempt remains in the private test row's `prior_attempts` audit history. Migration `20261222142458_welcome_owner_approved_retry.sql` adds a single-use operator approval flag; the HTTP caller cannot authorize another attempt. The December 22 authorization was consumed and is false again. No customer record or membership was created or changed by either test.

## Existing setup verified

The December 7 account document, DNS CSV and dedicated Supabase SMTP CSV were recovered from `E:/1) A.I. Projects/3) Amazon AWS Email Setup`. Leave these originals outside Git and release ZIPs.

Supabase Auth is configured for `email-smtp.us-east-2.amazonaws.com`, port 587, with sender `no-reply@writersblockstudios.com` and sender name WritersBlock Studios. Its SMTP username matches the original file. A direct TLS and SMTP authentication check using the saved credentials succeeded without sending any message. The live stored password was not viewed or changed.

All three saved DKIM CNAME records match public DNS. The current DMARC policy is quarantine, whereas the saved December file used none. No DNS records were changed.

## Installed components and remaining activation steps

1. Apply `20261221202808_welcome_email_queue.sql`. It adds private, RLS-protected welcome bookkeeping, three registration/link triggers and service-only worker RPCs. It generates a limited delivery-job token privately in the existing Supabase Vault. Existing accounts are not backfilled. No membership, payment, login-code, balance or manuscript data is changed.
2. Deploy `supabase/functions/wbs-welcome-email` as an Edge Function with gateway JWT verification disabled because it validates the dedicated job token through a service-only database RPC before doing any work. Customer callers cannot submit recipients, membership editions or email content.
3. Reuse the original, verified SES SMTP credentials in the existing Supabase project's Edge Function secrets. Set `WBS_SES_SMTP_HOST=email-smtp.us-east-2.amazonaws.com`, `WBS_SES_SMTP_PORT=587`, `WBS_SES_FROM=no-reply@writersblockstudios.com`, and privately load `WBS_SES_SMTP_USERNAME` and `WBS_SES_SMTP_PASSWORD` from the recovered CSV. Set `WBS_WELCOME_EMAIL_ENABLED=false` during installation. Do not print or commit credential values. Do not create an AWS account, IAM user, sender identity or replacement mail service.
4. Apply `20261221203349_welcome_email_schedule.sql`. It creates a disabled once-per-minute delivery job. Auth's existing SMTP configuration remains separate and unchanged.
5. `20261221213816_welcome_email_owner_test.sql` installed a service-only test controller with the fixed recipient `dave@baysidegraphics.com`. A unique singleton permits one test claim; it cannot be reset by an HTTP caller. The worker's authenticated `test` operation bypasses only the customer-sending switches, sends a TEST-labelled preview and creates no customer account or Trial. The first attempt failed in the original SMTP client's background command handling, leaving delivery uncertain. It has not been resent. Replaced that client with pinned `nodemailer@10.6.10`; the hosted authenticated `verify` operation then proved TLS/SMTP authentication without sending mail. Any additional test requires renewed owner approval and a reviewed operator action; do not silently reset this test record.
6. After the test and approval, enable the welcome worker flag, the private sending setting and the cron job. Only eligible registrations captured after installation are considered. No retrospective bulk email.

## Trigger behavior

- A new WBS user row is recorded as a candidate. It becomes eligible only when an active account link points to an Auth-confirmed, non-banned email matching that account.
- Trial needs active, unexpired seven-day access. Developer/Studio need an active, server-recorded edition. A pending paid registration is not welcomed as paid.
- A unique owner key allows one initial welcome across repeated updates, account links and ordinary logins. Subsequent upgrades do not generate another initial welcome.
- The worker rechecks eligibility before claiming. Registration performs no SMTP or HTTP request. A queue exception is logged without customer details and cannot block registration; operators must review `WBS_WELCOME_QUEUE_FAILED` logs because those errors can require manual queue recovery.
- Claims are atomic. Accepted messages are not resent. An ambiguous SMTP outcome or abandoned claim is marked uncertain and is not automatically retried. SMTP acceptance does not prove inbox delivery.
- Credential availability and sending must be enabled before claiming. No API keys, login codes, passwords or payment data appear in customer welcome messages.

## Checks completed

Thirteen tests ran against a disposable, loopback-only PostgreSQL database: new/legacy account separation, all three memberships, paid activation, verified address matching, duplicate suppression, disabled delivery, private grants/RLS, worker authorization, concurrent claims, current access recheck, ambiguous outcomes, registration survival on queue failure and the fixed one-claim owner test. The real Edge handler and SMTP adapter also passed synthetic tests, including test and verification requests while customer sending is disabled. No customer email or production write was performed by these offline tests.

The hosted SMTP verification returned `smtp_verified=true` and `email_sent=false`. The separately approved December 22 send returned `result=accepted`; private test state is accepted. This establishes SES acceptance, not inbox delivery. No queued customer message was sent. Customer, credit-account and ledger row counts remained 15, 6 and 22 during installation. Existing Stripe and credits function source hashes remained unchanged; adding project secrets caused platform function-version increments without source changes.

## Stop and rollback

Disable `WBS_WELCOME_EMAIL_ENABLED`, set `wbs_mail.settings.sending_enabled=false`, and deactivate only cron job `wbs-welcome-email`. This stops new sends without affecting six-digit authorization emails. Retain queued, accepted and uncertain records. If trigger removal is required, drop only the three `wbs_welcome_*` triggers added by this migration. Never restore historical customer rows or remove existing Auth, payment or project tables.
