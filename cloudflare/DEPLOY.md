# LIFE ROADMAP Cloudflare staging (V2.00 preview)

Status: source-only staging, not deployed. Keep main/GitHub Pages V1.40 intact until real acceptance tests pass. Do not upload personal JSON backups or credentials to GitHub.

## Isolated infrastructure
Use a new Worker named life-roadmap and a NEW D1 database named life-roadmap-db. Do not reuse any English Practice Hub resources. Confirm no naming collision before creation. No R2 or paid plan is required by this preview; the daily snapshots are in D1, not independent disaster recovery.

## Deployment
1. Download the current private backup JSON from the original app. Keep it off GitHub.
2. In a terminal with Node.js and Wrangler, authenticate with your Cloudflare account using npx wrangler login. Clone/check out cloudflare-v2-staging.
3. From the repository root, run npx wrangler d1 create life-roadmap-db; put the returned NEW database ID in cloudflare/wrangler.jsonc (replace placeholder). Never use the existing language app DB ID.
4. From repository root run:
   mkdir -p cloudflare/public
   cp index.html cloudflare/public/index.html
   cd cloudflare
   npx wrangler d1 execute life-roadmap-db --remote --file=schema.sql
   npx wrangler deploy
   (Windows PowerShell: New-Item -ItemType Directory -Force cloudflare/public; Copy-Item index.html cloudflare/public/index.html before changing directory.)
5. The Worker denies all requests until Access configuration is set. In Cloudflare dashboard, enable Access specifically for this Worker and allow only the owner's verified email. Do not change account-wide settings. Set the Access team domain (hostname only, e.g. team.cloudflareaccess.com), application AUD, and owner's email with Wrangler secrets: ACCESS_TEAM_DOMAIN, ACCESS_AUD, OWNER_EMAIL. Enter values at the terminal prompt, never in chat or source. Validate JWT issuer/audience/email and signature. Preview URLs disabled. Confirm logged-out and disallowed-user requests return denial before importing any records.
6. Open the Worker URL reported by deployment, log in, restore the existing private JSON through the app's restore menu. Then use … > 클라우드 동기화 > 최초 업로드 only when server state is empty. Verify task/memo/recurrence counts. On another device use 클라우드 불러오기, NOT initial upload. Existing GitHub Pages localStorage does not transfer across origins automatically.
7. Acceptance tests before replacing original bookmark: authorized and unauthorized access; first upload; two devices with competing revisions (second stale PUT must return 409, no overwrite); offline edits and reconnect; download daily snapshot and verify restore using test data first; reload both browsers and verify actual content. Keep original backup and V1.40 intact until done.

## Current preview limitations
Automatic uploads occur after 1.8 seconds of inactivity once paired; other device updates are loaded manually, not live bidirectional sync. Conflicts block uploads until manual resolution; save a local JSON before loading remote. Failed requests can be retried manually or on reconnect. No silent merge. A single JSON snapshot is limited to 1.8 MB (D1 row limit 2 MB); a later migration to normalized tables or chunked storage is needed before that. Up to 30 distinct dates of latest successful save are retained in the same database (Korea time). These are not independent external backups; export important copies. No actual account authorization, Worker deployment, real D1 transaction, or browser test performed here.
