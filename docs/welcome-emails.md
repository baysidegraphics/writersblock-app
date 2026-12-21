# Membership welcome emails

Prepared copy; automatic sending is not enabled. These messages are separate from login verification codes and payment receipts.

## Trial

**Subject:** Welcome to WritersBlock Studios — your 7-day Trial

Welcome to WritersBlock Studios!

Your Trial is active until **{{trial_expiry_with_timezone}}**. You have 25 free Writer Credits for Short Story development in Stages 1–3: Concept Development, Plot Architecture and Scene Scripting.

Free credits last until they run out or your seven days end, whichever comes first. If credits run out sooner, use your own Gemini API key or get one to continue during your remaining Trial days. You can use that key after upgrading, too. Google charges for personal-key use separately.

Save and reopen one project. Your saved work is preserved for paid continuation. Trial access ends after seven days; upgrade to Developer or Studio to continue.

[Open WritersBlock Studios](https://writersblock-studios.streamlit.app/?access=trial)

[Gemini API Key Setup](https://writersblockstudios.com/google-api-key-setup.html)

Questions? Contact writersblock@baysidegraphics.com.

## Developer

**Subject:** Welcome to WritersBlock Studios — Developer Edition

Welcome to WritersBlock Studios!

Your **Developer Edition** access is confirmed. Your membership includes all 11 writing formats, Stages 1–4, 5 active projects and 5 retained project revisions, with eligible working-draft output.

Use your own Gemini API key for Quill and other AI features. In Project Management, open **Developer / API Key Setup**, enter your key, authorize its use and select **Activate My API Key**. Google usage charges are separate from your WBS membership. Manual writing and eligible saving do not require a key.

[Open WritersBlock Studios](https://writersblock-studios.streamlit.app/?access=login)

[Gemini API Key Setup](https://writersblockstudios.com/google-api-key-setup.html)

Questions? Contact writersblock@baysidegraphics.com.

## Studio

**Subject:** Welcome to WritersBlock Studios — Studio Edition

Welcome to WritersBlock Studios!

Your **Studio Edition** access is confirmed. Your membership includes all 11 writing formats and all 6 stages, with no membership project or revision cap. Final output remains subject to the application's review and approval requirements.

Use your own Gemini API key for Quill and other AI features. In Project Management, open **Studio / API Key Setup**, enter your key, authorize its use and select **Activate My API Key**. Google usage charges are separate from your WBS membership. Manual writing and eligible saving do not require a key.

[Open WritersBlock Studios](https://writersblock-studios.streamlit.app/?access=login)

[Gemini API Key Setup](https://writersblockstudios.com/google-api-key-setup.html)

Questions? Contact writersblock@baysidegraphics.com.

## Sending requirements

- Send only to the verified account email after successful registration: Trial creation for Trial, or confirmed paid membership activation for Developer/Studio. Do not send from a client-submitted tier, checkout redirect or login retry.
- Use the actual server-recorded Trial expiry, including timezone. Sending an email must never start or extend a Trial.
- Record one welcome event per account and membership activation. Deduplicate payment/webhook retries and ordinary logins. An upgrade can receive the new edition's welcome once.
- Keep provider acceptance separate from inbox delivery. An email failure must not revoke a valid membership or trigger another payment.
- Include no API keys, verification codes, passwords or payment details.
- Select and verify an outbound sender before enabling delivery. Google Billing budget alerts provide owner billing notifications; they do not send WBS customer welcome emails.

No authentication, payment handler, database trigger or outbound email configuration was changed to prepare these drafts.
