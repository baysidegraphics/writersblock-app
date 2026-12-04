# WBS modular integration — HOLD before main

This branch contains the complete frozen WBS_MODULAR_20261204_03533310145e source, not a partial correction overlay. All 437 files match SOURCE_MANIFEST.json. Root app.py is the commercial entrypoint; do not select staging_app.py or a test adapter. Existing production-only files are preserved.

The same existing Streamlit app resource/URL must be retained if promotion is later authorized. No merge, deployment, schema migration, credential rotation or security change is authorized by this branch.

Configuration uses existing server-side SUPABASE_URL and SUPABASE_KEY; the app requires a publishable/anon application key and the installed Auth/account/checkpoint RPCs listed in DATABASE_CONTRACT.json. Gemini is resolved by core/runtime_startup.py from existing server-side GEMINI_API_KEY. Quill shares the configured backend. Existing Stripe purchase-link and Affitor configuration paths are retained without changing service credentials or endpoints. No secret values are included here.

Live database compatibility is NOT verified. Required RPC presence/signatures, account mapping, ownership/RLS and actual saved-project access must be checked read-only against the existing live database before promotion. If incompatible or missing, stop; do not apply historical migrations or redirect to a different database.

Rollback source points: original pre-maintenance 8c9957129a364a18da6f0c8b3ab4a1233e11dd9f; current maintenance f4cf7127037938b57565a85131327783044457c3. Git source anchors do not prove the actual serving runtime/settings or a live rollback drill.

Local/synthetic verification is separate from actual hosted Auth, provider, payment and database acceptance. No paid provider call or production test write is part of this transfer. Further live checks and explicit owner authorization remain mandatory before main.
