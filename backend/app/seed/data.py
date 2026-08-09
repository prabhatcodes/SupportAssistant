from typing import Any

TICKETS: list[dict[str, Any]] = [
    {
        "id": 401,
        "subject": "Stuck in login loop after Okta cert rotation",
        "body": "We rotated our Okta signing certificate yesterday and now everyone who tries "
        "to sign in via SSO bounces back to the login page. No error shown, just redirects "
        "forever. Regular email/password logins still work for the two admins who have them. "
        "40+ users affected, this is blocking our Monday reporting.",
        "status": "open",
        "category": "auth",
        "created_at": "2026-08-03T08:12:00Z",
        "resolved_at": None,
    },
    {
        "id": 402,
        "subject": "Double charged after adding seats mid-cycle",
        "body": "Added 5 seats on July 14th and the card was charged $240, but then the August 1 "
        "invoice ALSO includes those seats at full price. Looks like we paid twice for the same "
        "period? Invoice numbers INV-8841 and INV-8907.",
        "status": "resolved",
        "category": "billing",
        "created_at": "2026-08-01T14:30:00Z",
        "resolved_at": "2026-08-02T10:05:00Z",
    },
    {
        "id": 403,
        "subject": "CSV export cuts off at 10,000 rows",
        "body": "Exporting the events table for June gives me exactly 10000 rows every time, but "
        "the dashboard says there are 34,502 events in that range. No warning anywhere that the "
        "export is truncated. Is there a limit? How do I get the full data?",
        "status": "resolved",
        "category": "exports",
        "created_at": "2026-07-08T11:47:00Z",
        "resolved_at": "2026-07-09T09:20:00Z",
    },
    {
        "id": 404,
        "subject": "Getting 429s way under the documented rate limit",
        "body": "Docs say 120 requests/min on the Growth plan but we start getting 429 responses "
        "at around 60 req/min on POST /v2/events. Headers show X-RateLimit-Remaining: 0. We're "
        "batching like the docs suggest. Are burst limits a thing? Nothing about them in the docs.",
        "status": "open",
        "category": "api",
        "created_at": "2026-08-05T16:22:00Z",
        "resolved_at": None,
    },
    {
        "id": 405,
        "subject": "Locked out of 2FA - lost phone",
        "body": "My phone was stolen over the weekend and my authenticator app is gone. I don't "
        "have the backup codes (I know, I know). I'm the only admin on our workspace. Account "
        "email is under my name, happy to verify identity however needed.",
        "status": "resolved",
        "category": "auth",
        "created_at": "2026-07-20T09:03:00Z",
        "resolved_at": "2026-07-21T15:40:00Z",
    },
    {
        "id": 406,
        "subject": "Postgres data source stuck on 'syncing' for 3 days",
        "body": "Connected our read replica on Friday, status has said Syncing ever since. The "
        "connection test passes. Table list shows up fine. Just never finishes the initial sync. "
        "It's about 80GB across 40 tables if that matters.",
        "status": "closed",
        "category": "data",
        "created_at": "2026-06-15T13:55:00Z",
        "resolved_at": "2026-06-18T11:12:00Z",
    },
    {
        "id": 407,
        "subject": "Slack alerts stopped after we renamed our workspace",
        "body": "We renamed our Slack workspace from acme-corp to acme and all Beacon alert "
        "notifications silently stopped. The integration still shows as Connected in settings. "
        "Reconnecting it fixed things but you should probably surface an error instead of "
        "failing silently.",
        "status": "resolved",
        "category": "integrations",
        "created_at": "2026-07-28T10:15:00Z",
        "resolved_at": "2026-07-28T16:44:00Z",
    },
    {
        "id": 408,
        "subject": "Need invoice with VAT number for procurement",
        "body": "Our finance team can't process the July invoice because it's missing our VAT "
        "number (EU company). I added it under Billing Settings > Tax Info last month but "
        "invoices still don't show it. Can you reissue INV-8865 with VAT DE813992525 on it?",
        "status": "open",
        "category": "billing",
        "created_at": "2026-08-06T09:30:00Z",
        "resolved_at": None,
    },
    {
        "id": 409,
        "subject": "Scheduled email report arrives completely blank",
        "body": "The Monday 8am revenue report email started arriving with an empty body about "
        "two weeks ago. The dashboard itself loads fine in the app. Same thing happens on the "
        "test send. We're on the annual Growth plan, report was set up in March and worked "
        "until mid-July.",
        "status": "resolved",
        "category": "exports",
        "created_at": "2026-07-27T08:41:00Z",
        "resolved_at": "2026-07-30T14:02:00Z",
    },
    {
        "id": 410,
        "subject": "Webhook signature validation fails intermittently",
        "body": "Roughly 1 in 20 webhook deliveries fails our HMAC check. Same secret, same code "
        "path. Failed ones always seem to be retries. Are you maybe re-signing retried "
        "deliveries with a new timestamp while we compare against the original? Our tolerance "
        "window is 5 minutes.",
        "status": "resolved",
        "category": "api",
        "created_at": "2026-07-12T19:08:00Z",
        "resolved_at": "2026-07-15T10:30:00Z",
    },
    {
        "id": 411,
        "subject": "Android app crashes opening a shared dashboard",
        "body": "Pixel 8, Android 15, app version 4.2.1. Tapping any dashboard shared via link "
        "crashes the app instantly. My own dashboards open fine. Stack trace from logcat "
        "attached mentions NullPointerException in ShareTokenResolver.",
        "status": "closed",
        "category": "mobile",
        "created_at": "2026-06-20T17:25:00Z",
        "resolved_at": "2026-07-02T09:00:00Z",
    },
    {
        "id": 412,
        "subject": "SAML users created without team assignment",
        "body": "New users provisioned through SAML JIT land in the workspace with no team, so "
        "they see an empty workspace and file tickets with us asking if the product is broken. "
        "We're sending the team attribute as 'beacon_team' in the assertion. Is the attribute "
        "name wrong?",
        "status": "resolved",
        "category": "auth",
        "created_at": "2026-07-05T12:18:00Z",
        "resolved_at": "2026-07-07T11:55:00Z",
    },
    {
        "id": 413,
        "subject": "BigQuery sync doubled our row counts after a retry",
        "body": "Thursday's sync failed halfway (your status page confirmed an incident) and the "
        "automatic retry seems to have re-inserted rows that already landed. events_daily now "
        "shows exactly 2x for July 30. Can you dedupe on your side or do we need to trigger a "
        "full resync?",
        "status": "open",
        "category": "data",
        "created_at": "2026-08-01T07:59:00Z",
        "resolved_at": None,
    },
    {
        "id": 414,
        "subject": "Transfer workspace ownership - previous admin left",
        "body": "Our workspace owner left the company two weeks ago and IT deactivated his email. "
        "Now nobody can change billing or add seats. I'm a workspace admin but the Transfer "
        "Ownership button asks for the current owner's confirmation, which is impossible. "
        "Domain-verified company account, happy to provide whatever proof you need.",
        "status": "resolved",
        "category": "account",
        "created_at": "2026-07-16T15:33:00Z",
        "resolved_at": "2026-07-18T13:21:00Z",
    },
    {
        "id": 415,
        "subject": "Downgraded but still billed for old seat count",
        "body": "We reduced from 25 to 15 seats on June 28th ahead of the July renewal but the "
        "July 1 invoice still charged all 25. Settings page shows 15 seats. Support chat bot "
        "kept sending me to the pricing FAQ which does not cover this at all.",
        "status": "resolved",
        "category": "billing",
        "created_at": "2026-07-02T10:09:00Z",
        "resolved_at": "2026-07-03T16:47:00Z",
    },
    {
        "id": 416,
        "subject": "PDF export chops off wide tables",
        "body": "Any dashboard with a table wider than ~8 columns exports to PDF with the "
        "rightmost columns just missing. No horizontal pagination, no scaling option. Landscape "
        "orientation helps a little but our ops table has 14 columns.",
        "status": "closed",
        "category": "exports",
        "created_at": "2026-06-11T14:50:00Z",
        "resolved_at": "2026-06-12T10:35:00Z",
    },
    {
        "id": 417,
        "subject": "Pagination cursor expires in the middle of a big export",
        "body": "Pulling all events via GET /v2/events with cursor pagination. Somewhere around "
        "page 400 the cursor comes back 410 Gone. Docs don't mention cursors expiring. We can "
        "restart but that re-reads 4M events. What's the cursor TTL and is there a way to "
        "checkpoint?",
        "status": "resolved",
        "category": "api",
        "created_at": "2026-07-22T21:14:00Z",
        "resolved_at": "2026-07-24T09:26:00Z",
    },
    {
        "id": 418,
        "subject": "Zapier trigger fires twice for every event",
        "body": "Our 'New Alert' zap runs twice for each alert since around August 1st. Zapier "
        "task history shows two identical payloads a few seconds apart with different delivery "
        "ids. Burning through our Zapier task quota at 2x speed.",
        "status": "open",
        "category": "integrations",
        "created_at": "2026-08-04T11:38:00Z",
        "resolved_at": None,
    },
    {
        "id": 419,
        "subject": "Password reset emails never arrive",
        "body": "Trying to reset my password, no email after 10+ attempts over two days. Checked "
        "spam. Our IT says your emails fail SPF for beacon-mail.io and get dropped by our "
        "gateway before spam filtering even runs. Other Beacon emails (reports, alerts) arrive "
        "fine — different sending domain apparently.",
        "status": "resolved",
        "category": "auth",
        "created_at": "2026-06-25T08:20:00Z",
        "resolved_at": "2026-06-27T12:10:00Z",
    },
    {
        "id": 420,
        "subject": "Daily rollups off by one day for Sydney team",
        "body": "Our Sydney team's daily numbers land on the wrong calendar day. Their Monday "
        "events show under Sunday. Workspace timezone is set to Australia/Sydney but rollups "
        "look like they're bucketed in UTC. US teams see correct days, which fits the UTC "
        "theory since the offset is smaller.",
        "status": "resolved",
        "category": "data",
        "created_at": "2026-07-09T23:45:00Z",
        "resolved_at": "2026-07-11T06:30:00Z",
    },
    {
        "id": 421,
        "subject": "Push notifications ignore quiet hours",
        "body": "Set quiet hours 22:00-07:00 in the iOS app months ago, still getting alert "
        "pushes at 3am when the on-call threshold trips. Setting shows as enabled. iPhone 15, "
        "app 4.1.9. My co-worker on Android says quiet hours work for her.",
        "status": "closed",
        "category": "mobile",
        "created_at": "2026-06-08T07:02:00Z",
        "resolved_at": "2026-06-30T18:15:00Z",
    },
    {
        "id": 422,
        "subject": "Merging two workspaces after acquisition",
        "body": "We acquired a company that also uses Beacon. Both workspaces have a year+ of "
        "dashboards, data sources, and API integrations. Is there a supported merge path, or a "
        "bulk export/import? Losing their alert history would be a problem for compliance.",
        "status": "resolved",
        "category": "account",
        "created_at": "2026-07-14T13:27:00Z",
        "resolved_at": "2026-07-25T17:50:00Z",
    },
    {
        "id": 423,
        "subject": "Bulk import times out on payloads over ~5MB",
        "body": "POST /v2/events/bulk returns 504 after exactly 30 seconds for payloads over "
        "roughly 5MB. Smaller batches work. Docs say the limit is 50MB per request. Splitting "
        "into 4MB chunks works but that's 10x the requests and we hit rate limits instead. "
        "Catch-22.",
        "status": "open",
        "category": "api",
        "created_at": "2026-08-07T18:05:00Z",
        "resolved_at": None,
    },
    {
        "id": 424,
        "subject": "Annual renewal charged a card we removed",
        "body": "Renewal on July 1 went through on a corporate Amex we deleted from the account "
        "in May after switching to invoicing. Finance is not thrilled. How did a removed card "
        "get charged, and can we get this moved onto the invoice terms we agreed with sales?",
        "status": "resolved",
        "category": "billing",
        "created_at": "2026-07-01T09:55:00Z",
        "resolved_at": "2026-07-08T14:12:00Z",
    },
    {
        "id": 425,
        "subject": "Jira sync creating duplicate issues",
        "body": "Every alert that syncs to Jira creates two identical issues about a minute "
        "apart. Started after we added a second Jira project to the integration. Only the "
        "first project gets duplicates, the new one behaves fine. Removing and re-adding the "
        "first project didn't help.",
        "status": "resolved",
        "category": "integrations",
        "created_at": "2026-07-18T16:40:00Z",
        "resolved_at": "2026-07-21T10:08:00Z",
    },
    {
        "id": 426,
        "subject": "Exports missing custom field columns",
        "body": "CSV exports include all the standard event fields but none of our custom "
        "fields (we have 6). They show fine in the UI table view. Export dialog has no field "
        "picker so I can't tell if this is intentional. Need plan_tier and region columns for "
        "our BI tool.",
        "status": "closed",
        "category": "exports",
        "created_at": "2026-06-19T12:12:00Z",
        "resolved_at": "2026-06-20T15:28:00Z",
    },
    {
        "id": 427,
        "subject": "Session expires every hour, constant re-login",
        "body": "Since last week I get logged out roughly every 60 minutes, across Chrome and "
        "Firefox, two different machines. Colleagues are fine. I do connect through our "
        "corporate VPN which rotates egress IPs — could that be invalidating my session? Any "
        "way to bind sessions less aggressively?",
        "status": "resolved",
        "category": "auth",
        "created_at": "2026-07-24T09:17:00Z",
        "resolved_at": "2026-07-26T11:41:00Z",
    },
    {
        "id": 428,
        "subject": "Snowflake connector rejects key-pair auth",
        "body": "Setting up the Snowflake source with key-pair authentication per your docs. "
        "Connection test fails with 'JWT token is invalid'. Same key works with SnowSQL. We "
        "use an encrypted private key — the form has no passphrase field, is that the "
        "problem?",
        "status": "open",
        "category": "data",
        "created_at": "2026-08-08T14:23:00Z",
        "resolved_at": None,
    },
    {
        "id": 429,
        "subject": "Need 12 months of audit logs for SOC2 audit",
        "body": "Our auditors need workspace audit logs covering Aug 2025 - Aug 2026. The UI "
        "only shows 90 days. Sales said longer retention exists on our plan when we signed. "
        "CSV or JSON export both fine. Deadline is end of this month.",
        "status": "resolved",
        "category": "account",
        "created_at": "2026-08-02T10:44:00Z",
        "resolved_at": "2026-08-05T09:18:00Z",
    },
    {
        "id": 430,
        "subject": "Sandbox API key accepted by production endpoint",
        "body": "Pretty sure this is a bug: our sandbox key (sk_test_...) successfully writes "
        "events to api.beacon.io/v2/events — production. We only noticed because test events "
        "polluted a real dashboard. Shouldn't prod reject test keys outright?",
        "status": "resolved",
        "category": "api",
        "created_at": "2026-07-30T20:31:00Z",
        "resolved_at": "2026-08-01T13:09:00Z",
    },
    {
        "id": 431,
        "subject": "Biometric login toggle greyed out on iPhone",
        "body": "Face ID toggle in the mobile app settings is disabled/greyed out. iPhone 14, "
        "Face ID works in every other app. We do have SSO enforced workspace-wide — does that "
        "disable biometric unlock? If so the UI should say why instead of just greying out.",
        "status": "closed",
        "category": "mobile",
        "created_at": "2026-06-05T11:29:00Z",
        "resolved_at": "2026-06-06T16:53:00Z",
    },
    {
        "id": 482,
        "subject": "Refund for unused seats after layoffs",
        "body": "We unfortunately had to let 12 people go last month and removed their seats on "
        "July 10th. We're on the annual plan paid through next March. Can we get a prorated "
        "refund or credit for the removed seats? Sales contract mentions a 'true-down at "
        "renewal' but our CFO is asking if anything can be done sooner.",
        "status": "resolved",
        "category": "billing",
        "created_at": "2026-07-11T15:06:00Z",
        "resolved_at": "2026-07-14T12:37:00Z",
    },
]


KB_DOCS: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "Setting up Okta SSO with SAML",
        "content": """Beacon supports SAML 2.0 single sign-on with Okta on the Growth plan and above.

To configure: in Okta, create a new SAML 2.0 app integration. Set the Single Sign-On URL to https://app.beacon.io/sso/saml/callback and the Audience URI to beacon-saml. Map the email attribute to the user's primary email — this is the only required attribute.

In Beacon, go to Workspace Settings > Authentication, paste the Okta metadata URL, and click Verify. Once verified you can enable Require SSO, which disables password login for all members except workspace owners.

Certificate rotation: Beacon reads the signing certificate from the metadata URL every 24 hours. If you rotate certificates in Okta, either wait for the automatic refresh or click Re-verify in the Authentication settings to force an immediate fetch. Until the new certificate is fetched, sign-ins will fail with a redirect back to the login page rather than an explicit error.""",
    },
    {
        "id": 2,
        "title": "Troubleshooting SAML login problems",
        "content": """Redirect loop at login: usually a stale signing certificate after IdP rotation. Force a metadata refresh via Workspace Settings > Authentication > Re-verify. The loop happens because signature validation fails before an error page can be rendered.

Users provisioned without a team: Beacon reads the team from a SAML attribute named beacon_teams (plural). Assertions sending beacon_team or team are ignored and the user lands with no team assignment. The attribute value must match an existing team name exactly, case-sensitive. Multiple teams can be sent as a comma-separated list.

Clock skew errors: assertions are accepted with up to 3 minutes of clock skew. NTP drift on the IdP beyond that produces a 'Response expired' error.

'Invalid audience' error: the Audience URI in your IdP must be exactly beacon-saml — not the app URL. This is the most common misconfiguration we see.""",
    },
    {
        "id": 3,
        "title": "Two-factor authentication and account recovery",
        "content": """Beacon supports TOTP authenticator apps and WebAuthn security keys for two-factor authentication. SMS is deliberately not supported.

When you enable 2FA you receive ten single-use backup codes. Store these outside your password manager if your password manager is itself protected by the same 2FA device.

Lost device recovery: if you have backup codes, use one at the login prompt to get in, then re-enroll a new device under Account > Security. If you have no backup codes and other workspace admins exist, any admin can temporarily disable 2FA on your account from Members > Manage, which triggers a forced re-enrollment on next login.

If you are the only admin and have no backup codes, contact support. Identity verification requires a request from the account's registered email domain plus confirmation of recent billing details (last invoice number or last 4 digits of the card on file). Recovery is processed within one business day — this delay is intentional and cannot be expedited, as a safeguard against social engineering.""",
    },
    {
        "id": 4,
        "title": "API rate limits",
        "content": """Rate limits are enforced per API key, per minute, and vary by plan: Starter 30 requests/min, Growth 120 requests/min, Scale 600 requests/min.

Separate from the per-minute quota, all plans enforce a burst limit of 10 requests per second. Sustained bursts above this return 429 even when the per-minute quota has headroom. This commonly surprises clients that fire batched requests in parallel: 60 requests in the first 6 seconds of a minute will trip the burst limiter on any plan.

Every response includes X-RateLimit-Limit, X-RateLimit-Remaining, and X-RateLimit-Reset headers. On 429, honor Retry-After. Exponential backoff with jitter is recommended; the SDKs implement this out of the box.

Write endpoints (POST /v2/events, POST /v2/events/bulk) share one bucket; read endpoints have their own. The bulk endpoint counts as a single request regardless of payload size, so prefer it over individual writes when ingesting at volume.""",
    },
    {
        "id": 5,
        "title": "Webhook delivery, retries, and signatures",
        "content": """Beacon signs every webhook delivery with HMAC-SHA256 using your endpoint's signing secret. The signature covers the raw request body plus the X-Beacon-Timestamp header value.

Failed deliveries (non-2xx response or 10s timeout) are retried up to 5 times with exponential backoff over roughly 30 minutes. Retried deliveries are re-signed with a fresh timestamp at send time. If your verification code caches the timestamp from the first attempt, or enforces a short tolerance window, retries will fail your HMAC check even though the payload is unchanged. Always read the timestamp from the header of the delivery you are verifying. We recommend a 5 minute tolerance window measured against the header, not against the event's created_at.

Each delivery carries a unique X-Beacon-Delivery-Id, while the event id stays constant across retries — deduplicate on event id, not delivery id.

Endpoints that fail continuously for 3 days are automatically disabled and the workspace owner is emailed.""",
    },
    {
        "id": 6,
        "title": "Export limits for CSV and PDF",
        "content": """CSV exports from the UI are capped at 10,000 rows. The export completes silently at the cap — check the row count if you expect more. For larger extracts use the API's cursor pagination (no row cap) or a scheduled destination sync on the Scale plan.

Custom fields are excluded from CSV exports by default. Enable them per-export under Export > Advanced > Include custom fields; the setting is remembered per user.

PDF exports render dashboards at a fixed 1280px layout width. Tables wider than the layout are clipped, not paginated horizontally. Workarounds: landscape orientation (Export > Page setup) extends the width to 1650px, or split wide tables into multiple dashboard tiles.

Cursor pagination for API exports: cursors expire 15 minutes after issuance. For multi-hour extracts, checkpoint the last event timestamp and restart with a time-range filter instead of relying on a single cursor chain.""",
    },
    {
        "id": 7,
        "title": "Scheduled email reports",
        "content": """Any dashboard can be emailed on a schedule: Dashboard > Share > Email schedule. Reports render server-side as inline HTML with a PDF attachment on paid plans.

Blank report emails are almost always a rendering timeout. Dashboards that take longer than 60 seconds to fully load will send with an empty body. Common causes: a tile querying an unindexed custom field, or a date range widened to All Time. Fix the slow tile and use Send test to confirm; test sends run through the identical rendering pipeline.

Report emails come from reports@beacon-mail.io. Transactional email (password resets, security alerts) comes from a different domain, no-reply@beacon.io. If one category arrives and the other does not, have your email gateway check its policy for the missing sender domain — SPF and DKIM records exist for both, but corporate gateways sometimes trust only one.

Schedules pause automatically if the owning user is deactivated; another editor must re-own them from the dashboard's Share panel.""",
    },
    {
        "id": 8,
        "title": "Billing: proration, seat changes, and refunds",
        "content": """Adding seats mid-cycle: you are charged a prorated amount immediately for the remainder of the current cycle. The seats then appear on subsequent invoices at full price. The mid-cycle proration charge and the next full invoice cover different periods — this regularly reads as a double charge but is not. The invoice PDF's line-item dates show the exact period each charge covers.

Removing seats: seat removals take effect at the next renewal (annual plans call this true-down). You keep access to paid seats until then, and the renewal invoice reflects the lower count. Removals never generate an automatic mid-cycle refund.

Mid-cycle credits for removed seats on annual plans are handled case by case for reductions of 10 seats or more — contact support with the workspace name and the sales contract reference. Credits are issued to the account balance rather than the original payment method.

Payment methods: the renewal charge uses the account's default method captured at the start of the billing cycle. Deleting a card does not cancel an already-scheduled renewal charge against it; update the default method at least 24 hours before renewal. Tax/VAT numbers added under Billing Settings apply to invoices issued after the change — for reissues of past invoices, contact support.""",
    },
    {
        "id": 9,
        "title": "Seats, roles, and workspace ownership",
        "content": """Beacon has four roles: Owner, Admin, Editor, Viewer. Viewers are free on all plans and do not consume seats. Owner is a single user per workspace and the only role that can change billing, delete the workspace, or transfer ownership.

Ownership transfer normally requires confirmation from the current owner. If the owner has left your organization and their email is deactivated, support can execute a forced transfer: the request must come from an Admin on a domain-verified workspace, and we require written confirmation from another Admin plus 48 hours notice to the owner's registered address before completing it.

Deactivating a member frees their seat immediately but the seat count on your subscription is unchanged until you also reduce seats under Billing > Seats (see the billing article for when reductions take effect).

Audit logs record role changes, logins, exports, API key operations, and billing events. UI retention is 90 days; on Growth and Scale plans, full history back to workspace creation is available via export — support can generate an archive covering any range on request.""",
    },
    {
        "id": 10,
        "title": "Data source syncs: intervals, retries, and duplicates",
        "content": """Sync intervals by plan: Starter 24h, Growth 1h, Scale 15min. Initial backfill for large sources runs at lower priority and can take 24-72 hours for sources over 50GB; the status stays Syncing for the whole backfill. Backfills over 72 hours are automatically escalated to our data team — you do not need to file a ticket.

Failed syncs retry automatically from the last committed checkpoint. Syncs are idempotent per checkpoint: a retry after a mid-sync failure must not duplicate rows. If you see doubled data after an incident, the checkpoint itself was corrupted — trigger Full Resync from the source's settings page, which truncates and rebuilds the destination tables. Full resyncs of large sources are best started outside business hours.

Snowflake specifics: key-pair auth is supported, but encrypted private keys are not — the connector cannot prompt for a passphrase. Generate an unencrypted key restricted to a read-only Snowflake role, or use OAuth instead.

Postgres specifics: connect a read replica where possible. Initial sync uses a repeatable-read snapshot; very long backfills on a primary can bloat WAL retention.""",
    },
    {
        "id": 11,
        "title": "Timezones in rollups and dashboards",
        "content": """Events are stored in UTC. Display timezone is controlled per-dashboard (Dashboard Settings > Timezone), defaulting to the workspace timezone.

Daily rollup tables are a separate concern: rollups are bucketed in the timezone that was configured when the rollup was created, not the current workspace timezone. Changing the workspace timezone does not re-bucket existing rollups. If your workspace was created in UTC and later switched to another timezone, daily numbers will appear shifted by up to a full day for large offsets (Australia/Sydney is the classic case).

To fix an existing rollup's bucketing, recreate it: Data > Rollups > select the rollup > Rebuild with current timezone. Rebuilds are backfilled from raw events, so no data is lost, but large rebuilds can take several hours.

Half-hour and 45-minute offset timezones (India, Nepal, parts of Australia) are fully supported in both display and rollup bucketing.""",
    },
    {
        "id": 12,
        "title": "Production and sandbox API keys",
        "content": """Every workspace gets separate production (sk_live_) and sandbox (sk_test_) API keys. Sandbox writes go to an isolated environment wiped nightly at 04:00 UTC.

As of the July 2026 API release, production endpoints reject sandbox keys with a 403 and error code sandbox_key_on_production. Before that release, sandbox keys were accepted by production write endpoints — a known issue. If test data reached a production dashboard during that window, support can purge events by API key: provide the key's last 4 characters and the affected date range. Purges are irreversible and take up to 24 hours to reflect in rollups.

Key rotation: creating a new key does not revoke old ones. Keys can be individually revoked with a 24-hour grace period during which both old and new keys work, or immediately with Revoke now.

Scope keys to the minimum needed: keys can be restricted to read-only, write-only, or specific event collections under API Settings > Key permissions.""",
    },
]
