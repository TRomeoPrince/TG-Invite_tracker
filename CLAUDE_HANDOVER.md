# Inviter Tracker — Complete Claude Handover

**Prepared:** 2026-11-29  
**Canonical repository:** https://github.com/TRomeoPrince/TG-Invite_tracker  
**Primary branch:** `main`  
**Remote HEAD at audit:** `d0e84b480f824736594a6b45840eb910948f7921` (2026-09-28)  
**Telegram:** https://t.me/Inviter_Tracker_bot (`@Inviter_Tracker_bot`)  
**Owner:** TRomeoPrince  
**Status classification:** Existing working project with live-hosting history, but production deployment, backups, and latest runtime health **not verified** during this handover.

> **To Claude:** This is a continuity document, not a claim that every feature is currently deployed or tested. Inspect the repository and actual deployment before modifying code. Preserve user/referral data. Do not ask for or print tokens. Public repository: never commit secrets, backups, member data, or local Catalyst configuration.

## 1. Project purpose and product vision

Inviter Tracker is a Telegram bot for Telegram **groups, supergroups and channels**. It helps communities understand **who invited whom**, award fair credit for new members, build active/all-time leaderboards, run invite contests, and welcome new members. It should be approachable to ordinary users and admins through **inline buttons**, with a private bot dashboard rather than requiring everyone to memorize commands.

The owner wants the project to be available **24/7**, potentially scale across many Telegram communities, and spread organically through an unobtrusive `Powered by @Inviter_Tracker_bot` footer and add-to-group prompts. The bot should be a broadly usable community tool, **not permanently branded to one trading group**. A demonstration group was **Elite Funded Society**; its custom welcome text is group-specific.

### Product principles / non-negotiables

- An invitee may earn an inviter **one legitimate referral per chat**, based on immutable Telegram numeric IDs rather than changeable usernames.
- **No referral farming through leaving/rejoining.** An already-known invitee retains their first credited inviter even if they rejoin through a new link. Rejoining may reactivate the existing attribution but must never create fresh lifetime credit.
- Support both **personal invite-link tracking** and, where Telegram identifies a different human actor, **direct-added member tracking**.
- Track **active vs left** status without losing historical attribution.
- Member links should be delivered **privately**. In a group, `/link` produces a button directing the user to the bot DM, not a public invite-link dump.
- Bot administrator permission checks must be enforced, not merely hidden through UI.
- Group welcome message defaults exactly to `👋 HI, {USER}! How are you?`. Admin may enable/disable, customize with `{USER}`, and reset.
- No arbitrary mandatory contest growth threshold, e.g. **no hardcoded 200-member minimum**.
- Keep group chats clean by deleting Telegram's visible join/leave service notifications when permitted. Preserve welcome messages and tracking.
- Never silently clear/reset or migrate live records when deploying code.

## 2. History and progress

This bot began as a Python Telegram invite tracker with local polling and SQLite, then acquired an independent **Zoho Catalyst AdvancedIO webhook** implementation and Catalyst Data Store persistence.

Noteworthy GitHub commits (as audited from `main`):

| Commit | Purpose |
| --- | --- |
| `d0e84b4` | Delete native Telegram join/leave service notifications (latest audited remote change) |
| `34aa9c3` | Google Apps Script Drive backup receiver source |
| `912bbec` | Catalyst daily backup cron source |
| `dbfb648` | Viral growth prompts, contest logic, onboarding |
| `6b5ef2a` | Hosted welcome settings and private-chat filtering |
| `95a80a8` | Old SQLite-history CSV export script |
| `f4d4786` | Public privacy policy |
| `ed5ae92` | Ignore local Catalyst function configuration |

The README still calls itself **V0.2** and primarily describes the older local polling implementation. **It is partly outdated relative to the hosted code.** Use live code as technical authority and reconcile documentation.

As of the 2026-11-29 audit: GitHub showed **one branch (`main`)**, **no open pull requests**, and **no reported commit status checks** for HEAD. This does **not** prove that the user's Windows working tree is clean or that deployed Catalyst code matches `main`.

## 3. Repository inventory (actual remote tree)

```text
TG-Invite_tracker/
├── .env.example
├── .gitignore
├── README.md
├── PRIVACY.md
├── CATALYST_DATASTORE.md
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── bot.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── commands.py
│   │   └── members.py
│   └── services/
│       ├── __init__.py
│       └── referrals.py
├── functions/
│   ├── telegram_webhook/
│   │   ├── main.py
│   │   └── requirements.txt
│   └── daily_backup/
│       ├── main.py
│       └── requirements.txt
└── scripts/
    ├── export_sqlite_history.py
    └── google_drive_backup_receiver.gs
```

**Important:** The repo tree does **not** contain `catalyst.json`, `.catalystrc`, or `functions/telegram_webhook/catalyst-config.json`. The user initialized Catalyst locally; these deployment files may exist only on their Windows machine. `catalyst-config.json` is intentionally ignored because it may contain a token. Do not regenerate or overwrite deployment config casually without verifying the current project, function runtime, and environment.

## 4. Two runtime implementations — do not confuse them

### A. Local polling implementation (`app/`)

- Python, `python-telegram-bot` 22.x, SQLAlchemy async, SQLite default, PostgreSQL optional.
- `app/bot.py`: registers commands, callbacks, membership changes, join service messages; starts polling.
- `app/config.py`: reads `BOT_TOKEN` and `DATABASE_URL` via dotenv.
- `app/database.py`: SQLAlchemy async engine, creates schema.
- `app/models.py`: `User`, `Group`, `InviteLink`, `Referral` and referral methods.
- `app/services/referrals.py`: upserts, count functions, attribution logic.
- `app/handlers/commands.py`: older command/menu UI.
- `app/handlers/members.py`: join handling and temporary confirmation replies.

**Feature drift:** Local handlers do **not** yet mirror all hosted features such as admin welcome customization, contest controls, onboarding and native service message removal. Local `WELCOME_MESSAGE` uses older wording. Before treating local mode as a replacement for hosting, consolidate implementations and test behavioral parity.

### B. Hosted Catalyst webhook (`functions/telegram_webhook/main.py`)

- Separate Flask/AdvancedIO serverless handler using `zcatalyst-sdk`, `requests`, direct Telegram Bot API, and Catalyst ZCQL/Data Store.
- Loads `BOT_TOKEN` from environment; sends Telegram API requests via HTTP POST.
- Handles `message`, `channel_post`, `callback_query`, `chat_member`, `my_chat_member`.
- GET returns basic health JSON; POST accepts Telegram updates.
- Main functions include `_handle_message`, `_handle_callback`, `_handle_chat_member`, `_handle_my_chat_member`, plus datastore helpers.
- This is the **historically deployed** version. After webhook activation **do not run local polling simultaneously**. Telegram expects either webhook updates or polling, not competing consumers.

**Historical Catalyst deployment:** Project `Project-Rainfall`, US region; development AdvancedIO URL:

```text
https://project-rainfall-940873020.development.catalystserverless.com/server/telegram_webhook/
```

That URL is historical, **not** proof of present production deployment. A new Catalyst project was discussed but not verified as migrated. Check the live Catalyst project and actual registered Telegram webhook before changing either.

Local intended Windows checkout:

```text
C:\Users\USER\Desktop\Bots\TG-Invite_tracker
```

The user used Python 3.9 for Catalyst CLI deployment; this is not the same as the developer machine's newer Python for local polling.

## 5. Telegram workflow and UX

### Private dashboard

`/start` shows buttons for My Chats, Admin Stats, Add to Group, Add to Channel and Help. `My Chats` must show only actual group/channel entries, **never the user's private chat/profile** (this bug was fixed in hosted code by excluding `private` chat types). Selecting a tracked chat offers My Stats, My Invite Link, My Invitees, Leaderboard; admins additionally get Overall Admin Stats, Welcome Settings and Contest.

### Personal link

A normal group member sends `/link` in a group. Bot replies with a button for a private deep link:

```text
https://t.me/Inviter_Tracker_bot?start=link_<CHAT_ID>
```

A private `/start link_<CHAT_ID>` verifies membership, fetches existing personal link or calls `createChatInviteLink` and stores its owner attribution. Bot must be admin with relevant invite-link permission. Owner's personal link should remain stable where practical. The result also advertises bot installation in another group.

Channels and discussion groups have **different chat IDs** and may need different invite links. The bot only knows membership information Telegram actually sends; attribution is not magical or retroactive.

### Referral rules

`TG_Referrals` key concept is (`ChatID`, `InviteeID`) representing one invitee per chat, with `InviterID`, `Method` (`DIRECT_ADD` / `INVITE_LINK`), `Active`, `JoinCount`.

- Telegram `chat_member` transition from left/kicked to joined state triggers attribution.
- If `invite_link` corresponds to a bot-managed link, credit its original owner.
- Else, if Telegram provides a different user as the adding actor, credit that direct add.
- Ignore self-invites and bot accounts.
- Leaving sets `Active=false`.
- Returning sets `Active=true`, increments `JoinCount`, preserves the original inviter.

**Audit caution:** Catalyst code looks up existing rows before inserting; uniqueness is *conceptual*, but the deployment schema documentation does not define a true unique database constraint. Concurrent updates can race. Add reliable uniqueness/idempotency later.

### Join/leave notifications and welcome

- Hosted code sends custom group welcome text for `new_chat_members`; default `👋 HI, {USER}! How are you?`.
- Admin private-chat controls allow ON, OFF, custom text and reset.
- Latest commit deletes Telegram's native join and leave service messages using `deleteMessage`; bot needs **Delete Messages** permission.
- The welcome is posted as a reply to the join service message, which the bot subsequently deletes. Verify how this looks in Telegram after deletion; optionally send as a standalone message instead.
- Do not remove referral tracking or welcome delivery when cleaning system messages.
- Telegram bots cannot observe individual users' read receipts in a group. Do not claim read-triggered deletion.

### Growth / marketing

- Stats/leaderboard footer: `🤖 Powered by @<bot username>`.
- Buttons to add Inviter Tracker to other groups.
- Post-link prompt to invite community admins to install it.
- BotFather About/Description, robot display picture, landscape promo art and public `PRIVACY.md` were prepared; GitHub privacy policy exists.
- Demo imagery uses illustrative members and ranks, **not live metrics**.

## 6. Contests

Hosted contest system adds a per-chat current contest and separately attributed contest records.

`TG_Contests`: `ChatID`, `Active`, `Name`, `Prize`, `Generation`.  
`TG_ContestReferrals`: `ChatID`, `Generation`, `InviteeID`, `InviterID`, `Active`.

Admin can start a **new generation**, stop, name, set reward, publish an announcement and view current generation leaderboard. Referrals are counted for contest when the main referral is newly inserted; existing original referrals do not become new contest credits on rejoin. Leaving deactivates contest credit.

No required member threshold. Current implementation does **not** yet demonstrate timed contests, automatic end time, payouts, prize fulfillment, ranked winner verification, or comprehensive anti-fraud protections. Do not claim these exist. Multiple contest generations exist logically but UI only exposes current generation.

## 7. Catalyst Data Store schema

Source: `CATALYST_DATASTORE.md`.

| Table | Fields |
| --- | --- |
| `TG_Users` | TelegramUserID (Text), Username, FirstName, LastName |
| `TG_Chats` | ChatID (Text), Title, ChatType |
| `TG_InviteLinks` | ChatID, OwnerUserID, InviteLink, Revoked (Boolean) |
| `TG_Referrals` | ChatID, InviteeID, InviterID, Method, Active (Boolean), JoinCount (Number/Int) |
| `TG_ChatSettings` | ChatID, Enabled (Boolean), Message |
| `TG_Contests` | ChatID, Active (Boolean), Name, Prize, Generation (Number) |
| `TG_ContestReferrals` | ChatID, Generation (Number), InviteeID, InviterID, Active (Boolean) |

Catalyst generates `ROWID` — do not add it manually. Most IDs are stored as Text to avoid integer type limitations. Confirm actual deployed column types/defaults. **Do not drop or recreate existing tables to apply updates.** Always back up before migration. The bot's historical invite records may exist only in Catalyst, not GitHub.

### Old database migration

`scripts/export_sqlite_history.py` generates CSVs from an older SQLite file (`invite_tracker.db`, `invite_tracker.sqlite3`, or similarly named candidate) into `migration_export/`. This was created after a user complained that historical stats disappeared when moving from local SQLite to Catalyst. Historical migration completion is **not confirmed**. Avoid duplicate imports: reconcile by Telegram IDs and chat IDs.

## 8. Hosting, deployment and security

### Historical development deployment

On Windows CMD:

```cmd
cd /d "C:\Users\USER\Desktop\Bots\TG-Invite_tracker" && git pull && catalyst deploy --only functions:telegram_webhook
```

Do not blindly execute if the user's local working tree is dirty, project linkage differs, or a production migration is pending. Check `git status`, `git remote -v`, Catalyst `.catalystrc` / `catalyst.json`, function configuration, selected environment and target URL.

Historical webhook setup through Telegram `setWebhook`; supported update types include `message`, `channel_post`, `callback_query`, `chat_member`, `my_chat_member`.

Use Bot API `getWebhookInfo` to check current URL and delivery errors. A previous webhook returned HTTP 500 because `BOT_TOKEN` had disappeared from Catalyst environment variables; after restoring the value bot response resumed. **Do not confuse GET health success with a working POST handler.**

### Secret management

- Repository is **public**.
- `.gitignore` includes `.env`, `venv/`, `*.db`, `*.sqlite3`, and `functions/telegram_webhook/catalyst-config.json`.
- `BOT_TOKEN` is read from environment, not hardcoded in the inspected hosted code.
- A former token was shared in chat/screenshots. Treat it as potentially compromised unless rotated. Never copy it into this handover.
- Ensure a **fresh BotFather token** is held in private function configuration and reapply securely after deployment; refresh webhook registration if needed.
- Inspect Git *history* as well as current files for accidental secrets; `.gitignore` does not remove already tracked or historically committed secrets.
- Restrict Catalyst/Drive access to least privilege. Do not put backups, member CSVs or keys in the public repo.
- Consider encrypted backups, secret rotation, private folder permissions, and retention controls before scaling.

## 9. Daily backup design — source present, operational state unverified

Owner requested backups every day at **23:00 UTC** (= 02:00 EAT on the next date), saved to this Drive folder:

```text
https://drive.google.com/drive/folders/1wGYbuKYWSRR5L4aszAvfhxWe8BQkO-wX
```

Two source files **exist in `main`**:

- `functions/daily_backup/main.py`: Catalyst cron handler, ZCQL exports seven tables into zipped CSVs and `MANIFEST.json`, sends base64 ZIP via HTTPS request using `BACKUP_WEBHOOK_URL` and `BACKUP_SECRET`.
- `scripts/google_drive_backup_receiver.gs`: Apps Script receiver; checks script property `BACKUP_SECRET`, decodes ZIP, writes it into the configured Drive folder.

**Not verified:** creation/configuration of Apps Script web-app deployment, secret values, Catalyst daily backup function deployment, scheduled 23:00 UTC Cron, successful exported ZIP, Drive retention, monitoring, restore test, or direct user access to backups.

### Backup correctness/security tasks for Claude

1. Confirm Drive folder ownership and **private access**; do not assume a shared URL implies private.
2. Verify that Catalyst ZCQL `SELECT *` returns **all** rows for large datasets. Pagination/limits can silently lead to incomplete backups. Capture row counts and compare with independent counts.
3. Preserve schema metadata and timestamps needed for reliable restore. The current CSV column sets omit SDK ROWIDs (intentional for portability) but also omit historical timestamps if future schema adds them.
4. Add a manifest checksum, record counts and a verification step that opens every ZIP and validates each CSV.
5. Handle growing backup sizes, execution limits, retries, failure alerting, duplicate scheduled runs, and recipient endpoint timeouts.
6. Protect the Apps Script receiver: use strong secret/rotations, minimum privileges, and review whether passing secrets in request body is acceptable for the deployment. Never log payload, base64 archive, token, or secret.
7. Set up separate **pre-deployment** manual backups, ideally an independent second destination.
8. Build/test **restore** against a sandbox/new database before claiming disaster recovery.
9. The owner discussed `Daily`, `Manual`, and `Before Updates` folder organization and retention (daily 30 / monthly 12 / yearly long-term). The current receiver writes straight into the provided folder; these subfolders and retention automation are **not verified implemented**.

Never falsely state automatic backups are running just because source files exist.

## 10. Known design problems / technical debt

### High priority

- **No verified live backup**. Data portability is the user's top concern. Do backup setup, test and restoration before risky deployments.
- **Two implementations diverged**. Decide on a single source of truth; production is hosted direct-API code. If moving to async Python, migrate deliberately.
- **No automated test suite / CI visible** in audited `main`. Add offline unit tests and test webhook handlers with mocked Telegram/Catalyst clients.
- **Synchronous webhook latency**: DB lookups + repeated Telegram API calls (`getChatMember`, `getMe`, `sendMessage`) can exceed the provider's response time; GET health cannot prove POST success. Cache safely, reduce requests and instrument latency.
- **Webhook error handling** returns HTTP 200 with `{"ok":false}` after a processing exception. Telegram will not retry that update, potentially silently losing joins. Introduce durable idempotent update processing / dead-letter logging and carefully designed retry policy.
- **Database query limits/concurrency**: `_select` ZCQL `SELECT *` and string-built WHERE clauses require input handling, proper pagination and uniqueness. Larger bot usage can expose bottlenecks.
- **Contest on/off and rejoin edge cases**: study whether leave/rejoin after ending a contest affects settled ranks; do not re-credit original referrals.
- **Permission and permissions-grant onboarding**: bot needs admin privileges for personal links and delete rights for service cleanup; verify against Telegram actual API roles and channel behavior.
- **Security**: token exposure history, Git history audit, public repo, backup endpoint privacy.
- **Prod vs Development ambiguity**: no evidence that a current production URL or permanent scale-ready deployment was established. Never register a new webhook before confirming target function health and DB access.

### Medium priority

- `README.md` contains older path, older UI, and 0.2 feature list.
- Privacy policy contact/removal path is generic; add an actionable owner contact and verified retention/deletion workflow.
- Existing `TG_Chats` may contain previously stored private-chat rows, though hosted UI filters them.
- Personal links may be revoked externally: detect and recreate safely, respecting attribution.
- Onboarding message after adding bot to a channel may fail depending on permissions and posting identity; catch/log rather than silently hiding problems.
- `/stats` in a channel may have no identifiable human actor; prevent privilege bypass.
- Deleting a service message after welcome reply may leave awkward reply UI; test with real joins and leaves.
- Need rate limiting and abuse controls, observability, notifications, backup failure alerting, and an operator admin dashboard before large-scale viral use.
- The owner also considered a separate bot-monitoring product; not implemented in this repo.

## 11. Testing / acceptance checklist

Before shipping to new users:

- [ ] `/start` works in DM and tracked chats; buttons and deep links work.
- [ ] My Chats excludes private profile; admins see authorized chats only.
- [ ] Valid member gets own link; unauthorized / non-member does not.
- [ ] Same inviter link maps a real join correctly; another person's link maps to their numeric ID.
- [ ] Direct adds attribute actor if available.
- [ ] Existing join counted once; leave marks inactive; rejoin reactivates original credit **without a new lifetime referral**.
- [ ] Self invites/bot accounts never receive credit.
- [ ] Active/all-time stats reflect underlying records.
- [ ] Welcome default, ON/OFF, custom `{USER}`, reset work for authorized admins only.
- [ ] Native join/leave service messages disappear when bot has deletion permission; welcome remains; no accidental deletion of normal user content.
- [ ] Contest start/new generation, reward, announce, stop and leaderboard are correct; no required member thresholds.
- [ ] Group and channel are distinct tracked chats with separate IDs.
- [ ] User with no chat access cannot get private stats/links.
- [ ] GET health and actual POST delivery are reliable; monitor `getWebhookInfo.last_error_message`.
- [ ] Daily 23:00 UTC backup appears in target Drive folder, validates CSV data against Catalyst and can be restored into an isolated database.
- [ ] No secrets in repository, CI logs, backups shared publicly, or webhook logs.
- [ ] Redeployment doesn't alter tables, balances/records (for this bot: referrals and user attribution) or webhook location unintentionally.
- [ ] Simulate high message volume and repeat/duplicate Telegram updates.

## 12. First actions for Claude (recommended order)

1. **Read and inspect remote `main`** plus this handover. Ask user for local `git status` output or work with their checkout to see uncommitted local changes. Do not overwrite unknown local modifications.
2. Verify active Catalyst project (possibly still Project-Rainfall), functions, environment variables, data tables, webhook URL and logs without printing secrets.
3. Snapshot / back up the **actual live** Catalyst Data Store to the user's private Drive and validate record counts; do not introduce data migrations before backup.
4. Finish and test **23:00 UTC daily backup** scheduling; add failure alert and restore test. No production claim until successful verified run.
5. Create a tests suite and CI for shared invariant: one referral per invitee/chat; rejoin; leave; stable attribution; contest isolation.
6. Decide whether to stabilize existing webhook or migrate to unified async implementation with PostgreSQL while preserving all historical records. Any migration requires explicit user review and a reversible plan.
7. Bring docs and local code into parity with hosted features.
8. Monitor uptime / latency / Telegram errors and improve cold-start responsiveness.
9. Continue growth features only after correctness and data security are assured.

## 13. Operating rules, approvals, and Git hygiene

- Current GitHub branch `main` is the canonical published branch. Owner prefers shipping valid changes, but **do not push untested live-behavior changes, change webhook URLs, recreate tables, rotate credentials, or migrate production data without an explicit deployment plan and backup**.
- Never commit `.env`, local Catalyst function config, tokens, private data exports, backup archives, or SQLite databases. Add `migration_export/`, `*.zip`, and local backup paths to `.gitignore` if appropriate after confirming they aren't tracked.
- Verify `git status --short`, `git branch -vv`, `git fetch`, `git log --oneline --decorate --all -n 20`, `git diff`, `git diff --cached`, and `git remote -v` on local Windows machine. Connector cannot see those files without local access.
- Maintain a stable working build and record versioned checkpoints. Test locally or in non-production environment before deployment.
- For Windows user commands distinguish **CMD** (`&&`) from Windows PowerShell 5.1 (use semicolons, not `&&`).
- Project path: `C:\Users\USER\Desktop\Bots\TG-Invite_tracker`.
- Repositories and GitHub Projects are different; the owner also created a GitHub Project board `TELEGRAM BOTS` to organize bot work. That board need not move repository code.
- Protect user privacy and keep normal responses actionable and concise.

## 14. Verified vs unverified status at handover

| Item | Status |
| --- | --- |
| Public repo exists and accessible | **Verified** |
| `main` current remote SHA | **Verified:** `d0e84b4` prior to this document commit |
| Other remote branches | **None shown** by GitHub branch listing |
| Open GitHub PRs | **None shown** |
| Repo includes hosted Telegram webhook | **Verified source** |
| Repo includes welcome controls and contests | **Verified source** |
| Repo includes native service notification deletion | **Verified source** |
| Repo includes daily backup + Drive receiver code | **Verified source** |
| Configured live 23:00 UTC Cron and successful Drive ZIP | **Not verified** |
| Current BotFather token rotated | **Not verified** |
| Current registered Telegram webhook and production host | **Not verified** |
| Live Catalyst table row counts / successful restores | **Not verified** |
| Windows checkout has no uncommitted or unpushed files | **Cannot inspect remotely** |
| Automated CI/test pass | **No checks reported for audited HEAD** |

## 15. Links and references

- Repository: https://github.com/TRomeoPrince/TG-Invite_tracker
- Telegram bot: https://t.me/Inviter_Tracker_bot
- Privacy policy: https://github.com/TRomeoPrince/TG-Invite_tracker/blob/main/PRIVACY.md
- Schema: https://github.com/TRomeoPrince/TG-Invite_tracker/blob/main/CATALYST_DATASTORE.md
- Backup folder (check sharing permissions before uploading any member data): https://drive.google.com/drive/folders/1wGYbuKYWSRR5L4aszAvfhxWe8BQkO-wX
- Historical Catalyst development URL: https://project-rainfall-940873020.development.catalystserverless.com/server/telegram_webhook/

---

**Handover objective:** Claude should be able to inspect this public repository and continue work **without losing historical invite data, breaking existing users, or treating planned features as proven production features**. Validate backups and webhook health before risky modifications.
