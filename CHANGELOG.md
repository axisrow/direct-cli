# Changelog

## Unreleased

### Added

- **`campaigns list`: one grid-filter command for campaigns of ALL types
  (#982).** The captured GridCampaigns response already carries every
  campaign type — Мастера (`Source: "UAC"`) and ordinary campaigns
  (TEXT_CAMPAIGN, ЕПК/UNIFIED, `Source: "DC"`, ...) — so the new command
  reads the same browser grid capture `masters list` uses, without the
  Мастер-only source filter, and needs no API token. One unified status
  vocabulary replaces the old two-command splice: `--status
  launched|stopped|draft|archived|all` (default `launched`), where
  `launched` mirrors the web grid's «Запущенные» filter and includes
  `TEMPORARILY_PAUSED` campaigns (e.g. a Мастер with a future StartDate)
  that `masters list --status active` misses. Each row keeps the grid's own
  words: `RawStatus` (verbatim `primaryStatus`), unified `Status` (unknown
  values like `MODERATION` pass through verbatim, matched only by `all`),
  verbatim `Type`/`Source`, `StartDate`/`EndDate`. The command opts out of
  the #904 API-credential bind gate per leaf (`browser_session_only`) —
  the `campaigns` group's API commands still require credentials.
  `masters list` itself is unchanged.
- **`strategies`: `MaximumVisibility` and `PayForConversionMaxProfit`
  strategy types from the live WSDL (#992, part of #986).**
  `strategies add|update --type MaximumVisibility` accepts
  `--weekly-spend-limit` / `--custom-period-*` and `--bid-ceiling`;
  `--type PayForConversionMaxProfit` accepts `--weekly-spend-limit` /
  `--custom-period-*`. `strategies get` gains
  `--strategy-maximum-visibility-field-names` and
  `--strategy-pay-for-conversion-max-profit-field-names`. The committed
  WSDL cache is refreshed to the 2026-12-28 snapshot (`campaigns`,
  `strategies`, `leads`, `general.xsd`, `generalclients.xsd`). The
  campaign side of the same API change (`BudgetIncreasePercent` and the
  two new strategy subtypes on `campaigns add|update`) is not implemented
  yet and is recorded as `missing_followup` audit rows pointing at #987.

## 0.5.7 — 2026-11-11

### Fixed

- **A live browser session is no longer reported expired because of a
  short-lived tracking cookie (#966).** Saved-session freshness is judged by
  the SSO pair (`Session_id`/`sessionid2`) alone; a jar without those
  cookies keeps the earliest-cookie rule, and session-only SSO cookies leave
  the expiry unknown instead of expired. This is the main-line change that
  the 0.5.6 hotfix (#984) backported onto the 0.5.x release line.

### Added

- **Headless auth contract, locked (#962).** `auth login` / `auth login api`
  are always headless — in a terminal too: they print the authorize URL
  (with pending PKCE), complete via `--code` / `--code -`, and never write
  the folder `.env`. The dialog flow (profile menu, code prompt, browser
  window, `.env` link) exists only behind explicit
  `auth login api --interactive` (terminal required; incompatible with
  `--format json`, `--start-pkce`, `--code -`, `--code-stdin`).
  `auth login browser` defaults to the headless Chrome import; the visible
  window requires explicit `--source manual` (terminal or `--allow-no-tty`).
  A terminal check may now only cause a refusal: the new AST guard in
  `tests/test_headless_auth_contract.py` enforces that, alongside the
  defaults lock, a real-pty acceptance test, the prompt/browser registry,
  doc-example parsing through live Click (`AGENTS.md` / `README.md` /
  `README_ru.md` / `CLAUDE.md`), and the dedicated
  `Headless auth contract` step in `quality.yml` (a meta-test asserts the
  step exists).
- **Cookie-only SSO probe: server-revoked sessions are named, not guessed (#954).**
  When Yandex revokes the SSO session server-side, every browser flow used to
  read as the #870 "login page instead of Direct" ambiguity while the cookies
  stayed formally fresh. A single cookie-only `GET` to the campaigns grid (no
  browser, `urllib`) now settles it: a 3xx redirect to `passport.yandex.ru`
  means the session was revoked server-side, HTTP 200 without a captcha
  marker leaves the existing bot-challenge/expiry diagnosis in place,
  anything else is inconclusive and never blocks.
  - The probe runs on every auth failure: in the Chrome-import verify path
    and when a saved-session command fails mid-flight, a revoked verdict
    replaces the ambiguous error with an explicit "log in to Direct in Chrome
    and re-import" message.
  - `auth login browser --source chrome --no-verify` runs the same probe and
    refuses to save a jar the server no longer recognizes (that save was
    masking dead sessions under fresh-looking envelopes).
  - `auth status` (and `auth status browser`) report the probe verdict
    (`probe`: `alive`/`revoked`/`unknown`), the SSO cookie inventory
    (`sso_cookies`, `sso_cookie_names`: `Session_id`/`sessionid2`/
    `yandex_login`) and the envelope's `created_at`. `probe` and the SSO keys
    are new JSON keys; `masters status` renders the same payload.
- **`auth doctor` checks the saved session server-side; a captcha gate never
  reads as "alive" (#954).** The new `saved_session_server_side` check closes
  the gap `saved_session_fresh` names explicitly ("cookie expiry only —
  server-side validity is not checked"): it runs the same cookie-only probe
  and reports whether the server still accepts the saved jar. The probe
  itself now glances at a 200 answer for captcha markers — a SmartCaptcha
  gate (#426) is inconclusive, not "alive". Offline tests redirect
  `PLAYWRIGHT_SESSION_PATH` to a per-test tmp_path via an autouse conftest
  fixture (#964), so a test fixture can no longer overwrite the real
  `~/.direct-cli/playwright/session.json` (the 2026-10-29 accident).
- **MCP: `auth_setup` can now overwrite an existing profile via `force`
  (#970).** The CLI contract itself is unchanged — `auth login api --force`
  already refused nothing — but the MCP schema only exposed
  `code`/`login`/`profile`, so a stale token in an existing profile could
  not be replaced from MCP. The fix ships in the yandex-direct MCP plugin
  (plugin PR #331): `auth_setup` gained a `force` parameter (forwarded as
  the CLI's `--force`) and maps the CLI's overwrite refusal to a
  machine-readable `profile_exists` error with a `force=true` hint.
  Acceptance tests (schema exposure + real-CLI overwrite end-to-end) are in
  plugin PR #332; requires a plugin release newer than #331.

### BREAKING CHANGES

**`auth login` is headless again — interactive only behind `--interactive`
(#962).**

`direct auth login` / `direct auth login api` no longer start a dialog in a
terminal: no questions, no browser window, no `.env` write. They print the
authorize URL (with pending PKCE); finish with `--code` / `--code -` and
bind the folder explicitly with `direct auth write --profile NAME`. The
dialog flow returns behind `direct auth login api --interactive` (needs a
terminal; refuses `--format json` / `--start-pkce` / `--code -` /
`--code-stdin`). `direct auth login browser` now imports the Chrome session
headlessly by default; the visible login window is explicit
`--source manual` (terminal or `--allow-no-tty`). `--headful` stays a
removed stub naming `--source manual`.

Migration: scripts that answered the terminal login prompts pass
`--interactive` explicitly; CI/automation paths are unchanged (the headless
flow was already the non-tty behavior). Folders that were bound as a side
effect of a terminal login now bind explicitly via
`direct auth write --profile NAME`.

**One browser session: `~/.direct-cli/playwright/session.json`.**

The CLI-owned persistent Chromium profile (`~/.direct-cli/chrome-profile/`,
the old `direct masters login` flow) is removed. Browser commands read the
single saved session envelope and, when it is missing, corrupt or expired,
first copy the live session from the user's Chrome — automatically and
headlessly; no window opens for the copy, and Keychain may be asked once for
the cookie-decryption key. `direct auth login browser` remains the only
command that opens a window: it saves `session.json` directly instead of
creating a persistent profile.

Removed without aliases:

- `direct masters login` / `direct masters logout` (deprecated compatibility
  commands; use `direct auth login browser` / `direct auth logout browser`).
- `--profile-dir` on `auth status` / `auth status browser` and on
  `auth login browser --source manual` (kept for `--source chrome`, where it
  selects the Chrome user-data-dir to import from).
- `auth status browser` JSON keys `active_tier`, `active_source` and
  `persistent_profile` — the browser block is now the flat saved-session
  report (`exists`, `owner_login`, `expired`, `cookie_count`, `path`).
  NOTE: the yandex-direct MCP plugin parses this JSON and needs a matching
  follow-up release.

Migration: an existing `session.json` keeps working unchanged. Users who
only had the persistent profile do nothing — the next browser command
auto-imports from Chrome; `direct auth logout browser` additionally cleans
up a leftover `~/.direct-cli/chrome-profile/`. The #950 user-agent fix is
preserved: the manual login runs through the same context factory, so login
and reuse share one browser fingerprint.

### Added

- **`direct support list|get|send|rate` — correspondence with Yandex Direct
  support (#897).** The API has no support surface; the chat in the UI is a
  Yandex Messenger widget, so the new browser-backed group reads and writes
  that same private chat through the saved browser session (no `--login`).
  The chat is one continuous thread without ticket numbers, so conversations
  are inferred (a rating or the bot's auto-close ends one, a low rating does
  not, two days of support silence start a new one) and identified by the
  sequence number of their first message. `send` has no conversation id (there
  is one chat), asks for confirmation (`--yes` in scripts), supports
  `--dry-run`, is never retried, and presses Enter only after reading the
  input field back and finding exactly the message (a leftover draft stops
  it). `rate <1-5>` presses that button in the bot's «Оцените нашу работу»
  request — only while it is the newest message — with the same safeguards;
  `get` shows a bot message's answer options as `buttons`.
  `DIRECT_SUPPORT_CHAT_URL` overrides the chat URL.

### Fixed

- **`auth status --format json` mirrors the API fields at the top level
  again (#969).** The 4b541d9 split nested the bare `auth status` JSON
  payload under `api`/`browser`, and consumers reading the old flat
  contract — the MCP plugin's `_normalize_status_payload` reads
  `has_token`/`login` at the top level — always saw
  `not_authenticated`. The nested domains keep their shape (existing
  consumers are untouched); the `api` fields (`profile`, `source`,
  `has_token`, `login`, `expires_at`/`expires_in_seconds`, and the
  no-token `global_*` keys) are mirrored flat next to them. `auth status
  api --format json` is unchanged — the plugin-side fix is tracked in the
  yandex-direct plugin repo.
- **A live browser session is no longer reported expired because of a
  short-lived tracking cookie (#951 follow-up).** The saved-session
  `expired` flag — the gate that sends `open_session` to a Chrome import —
  took the earliest expiry across *all* cookies, so Metrica's `_ym_isad`
  (~2 days) flagged every session expired every other day although
  `Session_id`/`sessionid2` were good for a year. In any shell that cannot
  read Chrome's cookie database (macOS blocks it for apps without Full Disk
  Access) every browser command then failed with "no usable saved session".
  Freshness is now judged by the SSO pair alone; a jar without those cookies
  keeps the earliest-cookie rule, and session-only SSO cookies leave the
  expiry unknown instead of expired.
- **`masters suspend` dismisses its confirmation modal (#953).** The stop
  click now opens a confirmation dialog whose accept control is what
  actually suspends; the retry loop finds and clicks it, and a dialog it
  cannot dismiss is named in the final error. Resume has no modal — its
  errors say the dialog "was not searched for" instead of claiming it was
  not detected.
- **Browser sessions send a real Chrome user-agent (#950).** Yandex met the
  default Playwright UA (`HeadlessChrome` in headless) with
  `showcaptchafast` / the login page even on a valid cookie jar; every
  context this CLI creates (Chrome import, saved session, manual persistent
  login) now sends the Chrome/155 UA validated in the issue. The UA's
  platform token follows the host OS (`navigator.platform` /
  `sec-ch-ua-platform` keep reporting the real one); on macOS it is the
  exact token validated in the issue. Override: `DIRECT_BROWSER_UA` env.
  A persistent profile whose session was issued under the old UA may be
  re-challenged once — re-run `direct auth login browser` if that happens.
- **The missing-owner-stamp warning no longer blames "an older direct-cli"
  (#916).** An unstamped session means the identity cookie is absent, not
  that the save predates the stamp — wording fixed in both languages.

## 0.5.5 — 2026-10-27

### BREAKING CHANGES

**`auth login`/`auth status`/`auth logout` use `api|browser` subcommands; `--method`, `--interactive` and `--headful` are removed without aliases (#924).**

The two authorization domains — the Direct API OAuth token and the browser
session used by `masters`/`history` — now have explicit names:

- `direct auth login api` — OAuth login for API/v4 commands (what bare
  `direct auth login` did and still does: the owner-decided default is the
  API domain, and the old "Choose login method" menu is gone).
- `direct auth login browser` — manual login in a visible window for browser
  commands (`masters`, `history`, ...); visibility needs no flag anymore.
  `--source chrome` keeps importing an existing Chrome session headless;
  `--allow-no-tty` is the only surviving special flag — it lets a script
  open the login window without a terminal.
- `direct auth status api|browser` selects a domain; **bare `direct auth
  status` now reports both domains** (an `API:` and a `Browser:` block,
  previously the API-only default — parse the new `Browser:` section or use
  `auth status api` for the old behavior; combined JSON is unchanged:
  `{"api": ..., "browser": ...}`).
- `direct auth logout api --profile NAME` / `direct auth logout browser`
  (bare `auth logout` asks for a domain).
- `--profile` is valid in both domains; in the browser domain it is accepted
  and reported as ignored (browser sessions are shared). `--profile-dir`/
  `--chrome-profile` live only in the browser domain.
- In the API domain a terminal is now the interactive default: the login
  prints the URL, opens the browser, reads the code and binds the folder's
  `.env`. `--format json`, `--start-pkce` and `--code -` stay headless —
  unattended scripts are unaffected.

Every removed flag fails with `click.UsageError` naming the exact
replacement from `direct_cli/_auth_hints.py` — the same pointer the live
auth errors advise. Deprecated aliases (`playwright login`,
`masters login`/`logout`/`status`) keep their stdout formats; their
replacement notices now point at the new subcommand surface.

### Added

- **`campaigns get`: automatic ID batching and an honest answer for the
  weekly budget limit (#946).** Two gaps from the MCP-wrapper inventory
  workflow: (1) `--ids` lists longer than
  `CAMPAIGNS_GET_IDS_BATCH_LIMIT` (10 — the cap observed through the
  yandex-direct-mcp wrapper; the Direct API itself accepted 100/1000 in a
  2026-06-17 sandbox measurement, so the constant documents its source) are
  split into chunks, sent sequentially and concatenated in `--ids` order —
  output format unchanged, `--dry-run` prints every chunk request as a JSON
  array, `--limit` applies to the concatenated result. (2) `WeeklySpendLimit`
  is not a valid root `FieldNames` value (`CampaignFieldEnum`; live err 8000
  in the issue) and stays out of the CLI default fields — instead of a
  broken field, the README documents the working channel
  (`--text-campaign-field-names BiddingStrategy`, the WSDL-declared GET-side
  `Strategy*` structs) and offline guards in
  `tests/test_campaigns_get_weekly_limit.py` pin the enum map so the
  documented fail cannot silently drift. Not live-verified per the offline
  workflow; live confirmation is a follow-up.
- **Transport-layer guard: manifest of documented HTTP headers (#922).** The
  API-coverage model is blind to the transport layer — `Units` rode through
  the vendored client on every response for years while no CLI command showed
  it (#919), because a header is not a WSDL endpoint. `HEADERS_MANIFEST` in
  `tests/test_headers_manifest.py` now lists every HTTP header Yandex
  documents with a status — `surfaced` (where the CLI reads/shows/sends it),
  `planned` (issue filed) or `declined` (reason) — and the guard fails in both
  drift directions: a header documented by Yandex but missing from the
  manifest, or a manifest entry no longer documented on its cited page. The
  manifest sources are registry URLs, not literals: the Units headers
  (`Units`, `Units-Used-Login`, `Use-Operator-Units`) are documented on the
  `concepts/units` page, not on the «HTTP-заголовки» page that
  `docs_pages["headers"]` points at, so a `units` key was added to
  `RESOURCE_MAPPING_V5["reports"]["docs_pages"]` (mirrored on the axisrow
  fork per the #634 practice) and to `REPORTS_SPEC_URLS`; both pages are
  cached in `tests/reports_cache/raw/` (captcha-guarded by the existing
  freshness tests) so the guard runs offline.

- **Optional diagnostics output is now env-switched and hidden by default
  (#925).** Successful v5 API calls no longer print anything extra: the API
  Units points line is opt-in via `DIRECT_SHOW_UNITS=1`, which prints one
  stderr line per successful call — `API units: <spent>/<rest>/<daily limit>`
  (e.g. `API units: 10/20828/64000`), plus ` (used-login: <login>)` when the
  API returned `Units-Used-Login` (agency accounts). The v4 Live API returns
  no Units headers, so v4 commands stay silent under this switch. stdout is
  never touched,
  so pipes and `--format json` parsing are unaffected. `DIRECT_QUIET=0`
  restores the legacy behaviour for channels that had one (Units had none).
  Safety output — inherited-credential warnings (#909), sandbox notices, API
  warnings — is never suppressed. The switch registry
  (`direct_cli/optional_output.py`) is extensible: future optional channels
  (Reports `retryIn`/`reportsInQueue`) are added as one entry. Supported by a
  success-response hook in the vendored `tapi_yandex_direct` client, mirrored
  on `master` of the axisrow fork (axisrow/tapi-yandex-direct#28, merged) so
  `update_vendor.sh` keeps it (#634).

- **Saved browser sessions are stamped with their owner's Yandex login
  (#916, partial #907).** `session.json`'s envelope and the persistent
  profile's `.direct-cli-profile` marker now record the account the session
  belongs to, resolved from the same cookie jar the login verification runs
  on (`auth login browser --source chrome` and the verified manual login).
  `auth status browser`, `playwright doctor` and the import payload show the
  owner. Re-saving a session while a *different* owner is stamped prints a
  stderr warning naming both logins (Data-Safety class B: attributed write +
  replacement report) without blocking. Sessions saved before this change
  have no stamp and read as unknown — a soft fallback, not an error.

### Changed

- **`auth use` now reports the account switch (#915).** Switching the global
  active profile prints the old and new login next to the profile name —
  `Active profile is 'beta': login-alpha → login-beta.` — both read from the
  auth store (before and after the switch). A profile with no stored login
  (env profiles keep none) is shown by name; `(none)` marks the first-ever
  switch when no profile was active. Data-Safety class B: the global active
  profile feeds credential inheritance (#904), so a silent switch was a
  silent account change for every later command in unbound folders.

- **Folder binding defaults to a profile link; `auth logout` no longer wipes
  an unrelated `.env` binding (#917).** A folder's `.env` is a fallback
  mechanism, not the primary binding, and a raw token copy carries no
  profile identity. Now:
  - Binding writes a link — `YANDEX_DIRECT_BIND_PROFILE=<name>` in the cwd
    `.env` (no secret on disk; the token stays in the global profile store
    and resolves like an explicit `--profile`, sitting between the base env
    token and the active-profile rungs). The interactive bind menu asks
    "link or copy?" with link as the default; `direct auth write` links and
    offers `--copy-token` for the explicit raw-token copy; a terminal
    `auth login api` links the fresh profile without questions. Binding
    replaces the previous form — a folder has one binding.
  - `auth logout api --profile A` removes the folder link only when it
    names A. A link to another profile, a raw token copy, secret refs and
    the inherit flag are kept and reported; previously logout wiped every
    folder credential key, silently breaking a folder bound to profile B.
    A dangling link (the linked profile was removed elsewhere) fails loudly
    instead of silently falling back to another credential source;
    `auth status api` reports the link as `source=linked-profile`.

- **One canonical login pointer in every authorization error (#924, part 1 —
  non-breaking).** A new leaf module `direct_cli/_auth_hints.py` defines the
  canonical pointers — `direct auth login api`, `direct auth login browser`,
  `direct auth login browser --source chrome` — and every auth error and
  deprecated-command notice now advises exactly one domain-appropriate pointer.
  Previously a stale `masters list` session printed four contradictory
  suggestions, and a deprecated command's warning recommended different flags
  than the error of the same command. Commands and flags are unchanged; the
  `auth login api|browser` subcommand restructuring lands separately. An AST
  guard in `tests/test_unified_auth.py` bans literal login-command strings
  outside `_auth_hints.py`, so a second hint source fails CI.

- **No third-party browser automation is named in docs, code hints or
  fixtures (#906).** Recon-provenance notes in `direct_cli/browser/masters.py`,
  a historical changelog entry and the wizard fixture headers credited
  live-verified facts to an external Chrome-automation tool; issue #906 keeps
  third-party browser automation out of the CLI workflow entirely. The notes
  keep their facts and dates but describe the method neutrally (read-only
  recon against a real Chrome session). Session advice already pointed only
  at the native paths — the canonical pointers in `direct_cli/_auth_hints.py`
  (`direct auth login browser`, `direct auth login browser --source chrome`,
  the `direct playwright login` deprecation notice) — and command behavior
  is untouched. A repo-wide guard test
  (`tests/test_no_external_browser_automation.py`) fails on any future
  mention so it cannot quietly return.

### Fixed

- **The error-56 exhaustion message says how long to wait and stops blaming
  only local contention (#920).** After the transport gives up retrying a
  persistent reports 56 (the per-method 1-request-per-10-seconds quota), the
  final error now names the next backoff step — "Wait at least 160s before
  the next attempt" — instead of leaving the user to guess the interval, and
  adds the honest branch: when no other client or session is working with the
  account and the error still persists, the limit is stuck on the API side —
  live evidence from #920 shows a stuck 56 outlasting minutes-long waits
  (seven refusals across ~1 hour with pauses up to 300s) while the same
  report serves fine through REST. Retry spacing itself is unchanged: the
  first retry already waits the documented 10s window before re-requesting.

- **`masters get`'s overview render wait is hydration-aware and its timeout
  names the real suspect (#905).** The wait behind every wizard-overview
  command (`get`/`suspend`/`resume`/`archive`/`copy`) accepted the page once
  the `CampaignHeader.Title` node existed — but a React element mounts
  before its text is filled, and a wizard URL whose campaign does not exist
  under the session's account (#907's confirmed root for #905's run-wide
  "did not render within 30s" failures) never hydrates a header at all. The
  wait now polls explicit section-readiness markers: a DRAFT form's
  `CampaignHeader.Status` reading "Черновик" (the same criterion the DRAFT
  classifier uses), or the dashboard title carrying non-empty text. When the
  wait still times out, the error no longer leads with "Yandex may have
  changed the page's markup": it shows the URL the browser actually ended on
  (Yandex appends `?ulogin=<session account>`, so a foreign account is
  visible right there) and names the account check first. The 30s budget is
  unchanged — those failing pages never render, so a bigger timeout would
  only have burned longer per campaign.

- **Browser commands refuse a saved session that belongs to another account
  (#907).** After the user switched Yandex profiles in their real browser,
  every `masters`/`history` command silently worked on the wrong account and
  surfaced only as an unrelated "wizard page did not render" timeout. Opening
  a saved session (`open_session`, the shared stack behind both command
  groups) now compares the #916 owner stamp with the login the CLI's own
  credential chain considers active — the folder-linked profile's stored
  login, else base `YANDEX_DIRECT_LOGIN` next to a base token, else — only
  under the `YANDEX_DIRECT_INHERIT_GLOBAL` #904 opt-in, like the credential
  chain itself — the active profile's stored login (read-only, tokenless, no
  network). An
  explicit mismatch fails loudly before any navigation — `The saved browser
  session belongs to X, but the active CLI profile is Y — refusing to work
  on the wrong Yandex account. Re-login: direct auth login browser`. A
  session saved before the stamp existed stays a soft fallback: it opens,
  with one stderr warning (safety output — never silenced by `DIRECT_QUIET`).
  No anchor (browser-only setup, a stale global profile in a default
  no-binding folder, or a pre-#480 profile whose stored login is
  still an email) means no opinion instead of a guess.

- **`masters get` now reports the promotion goal (#911).** The overview page
  `get` already reads carries the "Цель продвижения" block, but its output
  stopped at CampaignId/Name/Status/LandingUrl/Stats — while
  `masters targetactions get --help` explicitly says "Use `masters get` to
  check the campaign's current promotion goal", and an empty
  `TargetActions: []` is uninterpretable without it. Each result now also
  carries `PromotionGoal` — the kebab key `update --promotion-goal` takes
  (`max-conversions`/`max-clicks`; a label the CLI doesn't know yet passes
  through verbatim) — and `GoalPrice` when the page renders the price field
  ("max-clicks" only). Pure pass-through of the already-fetched page, no
  flags, no extra navigation; existing keys and their order are unchanged,
  and a page without the block simply omits both keys as before (the DRAFT
  form, where the block is guaranteed, reports it via `print_warning`).

- **README campaign examples now pass `--dry-run` (#902).** Eight examples
  (four per language) used raw currency amounts instead of micro-currency:
  `--priority-goals` with values `80`/`20` (now `80000000`/`20000000`,
  advertiser currency × 1,000,000) and the CPM banner example with
  `--average-cpm 120`/`--strategy-spend-limit 1000` (now `120000000`/
  `1000000000`, micro-rubles). Copying any of them used to fail with the
  CLI's micro-scale validation hint; every fixed example was verified with
  `--dry-run` (exit 0, request printed). Documentation only — no CLI
  contract change.
- **`masters update`: a first save that applies nothing is now retried
  automatically — including when the target-actions guard fires (#870,
  NOT closed by #884).** The #882 auto-retry re-runs a value-set update
  whose save did not verify, but the section-preservation guard suppressed
  it in exactly the reported scenario: the guard's expected map folds in
  the REQUESTED price (`{**baseline, **requested}`), so a no-op first save
  failed both the `target_action_price[…]: expected …, page now shows …`
  check and the `target actions: …` guard line, and that guard prefix made
  the retry gate refuse to re-run — the operator still had to repeat the
  command by hand (live repro 2026-10-23, twice on `--target-action-price`).
  `_verify_saved` now compares the post-save table with the certified
  pre-save baseline: when they are EQUAL, the guard mismatch is a
  restatement of the requested-value mismatch, the error is annotated
  `no_op_save`, and the retry gate re-runs the update once inside the same
  call. Any divergence beyond the baseline (a dropped goal, a shifted
  untouched price — issue #876's silent loss), an unreadable table, or any
  other guard firing (audience tags / Metrika counters / sitelinks — where
  a retry would re-baseline from a possibly mutated page) keeps the
  fail-closed single-attempt behavior; two failed attempts still surface
  the final "did not save as requested" error with the "automatic retry
  has already run once" marker.
- **`--output` failures on reference commands no longer print a raw Python
  traceback (#903).** The `reference_output_options` decorator now wraps the
  command body in the shared error handler, so a failing output path (e.g. a
  directory) reports a short `✗` message to stderr and exits 1 — the same
  convention as API commands. This covers every user of the option stack:
  `trackingparams`, `dictionaries list-names`, `auth doctor` and the
  deprecated `playwright login|doctor` / `masters status` aliases. Normal
  stdout output and writing to a valid file are unchanged.

- **`--format table` keeps exact API numeric text (#901).** tabulate's
  default numeric parsing rounded money cells to six significant digits
  (`Cost = 123456.78` printed as `123457`, `AvgCpc = 123.456789` as
  `123.457`) silently, so the table showed different values than
  json/csv/tsv for the same response. Table cells are now rendered verbatim:
  string values from the API pass through unchanged, typed numbers print the
  same shortest round-trip text as json — no silent rounding, no warning
  needed. All-numeric columns keep their right alignment. json/csv/tsv/text
  output is byte-identical to before.

- **`campaigns get`, `keywordbids get`, `leads get`: `--dry-run` no longer
  requires an OAuth token (#899).** These three read commands built the API
  client before the `--dry-run` guard, so previewing the request without any
  credentials configured failed with «API token required» while every other
  `--dry-run` printed it. The client is now created after the dry-run branch,
  like in `ads get` and the shared `get` factory; the real (non-dry-run) path
  still resolves and checks credentials before calling the API.
- **`reports get`: API error 56 (method rate limit) now retries with
  exponential backoff (#918).** Yandex allows only 1 request per 10 seconds
  per method; with several `direct`/MCP clients sharing one account, each
  keeps consuming the other's window and the first 56 used to kill the
  command (the vendored client's own retry branches read the error code from
  the wrong payload key and never fire). Now the reports POST is retried up
  to 5 attempts, waiting 10/20/40/80s plus up to 50% jitter; each attempt
  logs `attempt N/5 … retrying in Xs` to stderr so a waiting CLI is
  distinguishable from a dead one. If the limit still doesn't clear, the
  final error names the likely cause — another client or session working
  with the same Yandex Direct account. Any other error code (53, 152, 506,
  9000, …) fails immediately as before.
- **`reports get`: `--from`/`--to` are bound to `--date-range-type
  CUSTOM_DATE` (#898).** Relative periods (`TODAY`, `YESTERDAY`, `LAST_*`,
  `ALL_TIME`, `AUTO`) no longer require the flags and build requests without
  `DateFrom`/`DateTo`, per the Reports spec ("required at CUSTOM_DATE and
  forbidden with other values"). Explicit dates alongside a relative period,
  and `CUSTOM_DATE` with either date missing, fail with a usage error instead
  of silently sending a forbidden combination.
- **`--format csv`/`--format tsv`: export no longer fails when later records
  carry optional fields missing from the first record (#900).** The column set
  is now the union of keys across all records (in first-seen order) instead of
  the first record's keys alone, so a record with an extra optional field
  (e.g. `TextAd` present only on `TEXT_AD` rows) gets its own column and rows
  missing a field export an empty cell — success no longer depends on row
  order. Explicitly passed `headers` still define the columns exactly as
  before.

- **`masters list`: intermittent grid-load timeout now retries internally
  (#912).** The campaigns grid's `GridCampaigns` data request is observed
  across two attempts — 30s, then 60s, with a fresh page load per attempt —
  before the command fails, so an ordinary slow page load no longer surfaces
  as a terminal error requiring a manual retry. The exhausted-attempts error
  is worded purely as the retryable timeout it is (the old text's "Yandex may
  have changed the grid's internal API" clause is gone); an unrecognized
  response structure keeps its separate, API-change message. New
  `masters list --timeout SECONDS` scales both per-attempt budgets for slow
  connections.
- **`masters targetactions get`: a populated goals table is no longer
  reported as empty (#910).** The "Целевые действия" table goes through a
  genuine, non-throwing EMPTY interval mid-hydration (the same race
  #750/#756 documented for the save guard), and the command answered with a
  single immediate read — landing in that dip silently returned
  `{"TargetActions": [], "Count": 0}` for a campaign whose table is
  populated, indistinguishable from genuinely empty (the audit over 28
  campaigns produced 2 false violations this way). The read is now the same
  settled, failure-aware snapshot the `--preserve-target-actions` guard
  uses: rows are reported only once their `{GoalId: Price}` identity is
  stable, and a rendered section whose rows never settle into a readable
  snapshot fails with an error instead of printing `Count: 0`. A genuinely
  empty table still answers `Count: 0`, and so does a max-clicks campaign
  (no section rendered) — the latter now pays the settle deadline (~20 s)
  before that answer, same as the guard path, because the same dips briefly
  unmount the section and its absence is only meaningful after settling had
  its chance.

## 0.5.4 — 2026-10-24

### Unified authorization

- **Existing profiles are never overwritten silently.** `direct auth login`
  refuses to write credentials into an existing profile (including the default
  `default`) without explicit `--force`; a fresh profile name is unaffected.
  Previously a headless completion replaced the profile's token, refresh token
  and OAuth client without warning. The refusal names the current owner's
  login, and replacing an existing `YANDEX_DIRECT_TOKEN` in the folder `.env`
  prints a warning.
- Authorization is headless and non-interactive by default, including in a
  terminal. Login dialogs require `--interactive`; manual browser login also
  accepts explicit `--headful`. TTY detection never selects an interactive mode.
- Chrome import no longer retries failed headless verification with a visible
  browser. Legacy browser login paths also require an explicit UI flag.

- Canonical API/browser login, status, logout and browser diagnostics now live
  under `direct auth`. Existing explicit login paths and JSON remain supported
  through deprecated adapters; credentials and browser storage are not migrated.
- Resource commands use saved browser sessions only. Missing, expired or rejected
  sessions fail with a login hint, without Chrome cookie import, Keychain access
  or retrying an operation. Move resource Chrome flags to explicit
  `direct auth login --method browser --source chrome`.
- API logout removes the selected local profile and this folder's binding;
  browser logout removes both CLI browser sessions. Source Chrome is untouched.
- Browser diagnostics skip Keychain and cookie decryption, preserving check names.

### BREAKING CHANGES

**A folder with no bound credentials has no credentials — the global active
profile is no longer inherited silently (#904).**

Since #489 a folder with no explicit credential binding (no cwd `.env`, no
`--profile`, no base env) silently resolved credentials from the global
active profile in `~/.direct-cli/auth.json` — every new project started
billing the last logged-in account, and `direct auth status` reported an
indistinguishable `source=oauth`. Now an unbound folder has no credentials:

- **Non-interactive sessions** (scripts, sub-processes — including the
  Yandex Direct MCP plugin): every API command fails with `UsageError` and
  binding hints until the folder is bound. New: `direct auth write --profile
  <name>` binds a folder without any prompts — it writes the profile's
  credentials to the cwd `.env` (merge, `0600`, the token is never printed);
  `--profile` is required, nothing is bound implicitly.
- **Terminal sessions** also fail without opening a login dialog. Explicit
  `direct auth login --interactive` offers API or browser authorization. The API menu
  binds a saved or newly authorized profile to the cwd `.env` immediately;
  a newly named profile does not change the global active profile.
  `--dry-run` still needs no credentials and stays silent.
- **`direct auth status`** in an unbound folder reports
  `source=null`/`has_token=false` plus a note about the global profile
  (`global_profile`/`global_login` in JSON) — the global profile exists, but
  it is not presented as this folder's credentials.
- **Opt-in**: `YANDEX_DIRECT_INHERIT_GLOBAL=1` restores the #489 behavior —
  the global active profile is inherited silently again, and `auth status`
  labels it `source=global-profile-inherited`.

Explicit bindings are unchanged and still win: `--token`, `--profile`,
base env, cwd `.env`. `--sandbox` does not bypass the gate — the sandbox
authenticates under the same profile login, so a wrong inherited account is
the same mistake there. A folder with only a partial credential ref (e.g.
an exported `YANDEX_DIRECT_LOGIN` and no token) no longer silently inherits
the global active profile either — the bind gate applies there too.

Migration: bind the folders you use via a `.env` file (`direct auth write`,
or run `direct auth login --method api` once per folder), pass `--profile`, or set
`YANDEX_DIRECT_INHERIT_GLOBAL=1` where inheritance is intended.

Offline tests are insulated from the same nondeterminism: the suite now
points `AUTH_STORE_PATH` at a per-test file by default (autouse fixture;
live tiers keep the real store so their profile fallback still works) and
runs under the inheritance opt-in, so offline tests no longer change
behavior with the developer's active `direct auth` profile. The `ruff` dev
pin moves to `>=0.16,<0.17` with the pre-0.16 default rule set pinned
explicitly in `[tool.ruff.lint] select`, so lint behavior no longer drifts
with the ruff version.

## 0.5.3 — 2026-10-07

### Fixed

**`masters update` — the whole-form save can no longer silently wipe the
campaign's target actions or Metrika counters, whichever field the call
mutates (#872).**

The edit page has exactly one save button and the save submits the WHOLE
form, so every update — not just a URL/UTM one — resubmits the "Целевые
действия" table and the counters section. The #836 protection (settled
pre-save baselines + pre-click guard + post-save verification) was gated
on `landing_url`/`tracking_params` being present, so a
`masters update --weekly-budget` run saved a mid-hydration, emptied
target-action table as a success: 4 live Мастер кампаний lost their
goals and stopped spending (0₽/day with a healthy weekly budget). The
protection now keys on the save itself: every mutating `update_master`
call reads the same baselines, refuses to click Save when a protected
section no longer matches its baseline ("Refusing to save"), and
verifies the untouched goal set after the reload — an unchanged-table
call with an unreadable baseline on a rendered section aborts instead of
saving blind. A max-clicks campaign (no target-actions section rendered)
and add/remove-target-action calls keep their existing semantics. On
success the result row now carries `TargetActions` — the verified goal
set that survived the save — so a `--from-file` batch shows the
protected goals per campaign instead of an implicit absence of failure.
Cost: an unchanged-table update spends a few extra seconds stabilizing
the section reads.

The protection also checks each goal's **price (CPA)**, not just which
goals are present (#876). The save resubmits every goal's bid, so a price
that shifts or resets while the goal stays would let the strategy keep
spending at a different bid with no visible symptom. Both the pre-click
guard and the post-save check now compare the full `{GoalId: Price}` map
(the baseline with any `--target-action-price` changes applied), and
`TargetActions` in the result row is `[{"GoalId": …, "Price": …}]`.

**`direct playwright login` — honest `verified` reporting (#870).**

`verified` in the command's output now reflects what actually happened:
a render timeout during verification saves the session with
`verified: false` and exit code 0 (previously the whole command failed;
the #692 invariant — never CLAIM a verified session without a rendered
page — is now carried by the explicit `false`, which JSON consumers
should check). A live check that lands on Yandex's login page judges the
auth cookies' (`Session_id`/`sessionid2`) `expires_utc` before claiming
they expired — long-lived tracking cookies no longer mask a dead session
— and a headless run gets one headful retry for the bot challenge. A
stale Chromium ProcessSingleton lock (a previous CLI browser process
that died with its `hostname-PID` symlink still on disk) is cleared and
the launch retried once instead of failing with a raw
`SingletonLock: File exists` traceback; `masters login` gained
`--allow-no-tty` for scripted runs whose window is visible anyway.

### Added

**`bidmodifiers` — live-only type `RETARGETING_SEARCH_ADJUSTMENT` (#871).**

Adds the search-retargeting bid modifier type the live API accepts but the
published WSDL and docs do not declare (confirmed by direct probes,
2026-10-07): the add payload nests under
`RetargetingSearchAdjustments` (a list, like `RetargetingAdjustments`),
requires `--retargeting-condition-id` together with `--value`, and `get`
selects it via `--types` alone — the type has no per-type
`RetargetingSearchAdjustmentFieldNames` parameter (the live API rejects it).

**Known limitation (#890):** Yandex currently rejects creating this
modifier server-side (5005 on every documented retargeting-list class,
while older types create fine on the same campaign) — the type appears to
be a half-enabled pilot. The CLI mirrors the confirmed signature so
`bidmodifiers add --type RETARGETING_SEARCH_ADJUSTMENT` works the moment
the API enables acceptance; `--dry-run` shows the exact payload.

**`masters list` — strategy and weekly budget per campaign.**

Every GridCampaigns row already carries the grid's «Бюджет и стратегия»
column (live capture 2026-10-03), so `masters list` now surfaces it with no
extra page request: `Strategy` (the grid's raw enum — `OPTIMIZE_CLICKS` /
`OPTIMIZE_CONVERSIONS` — passed through verbatim rather than remapped),
`WeeklyBudget` (`strategy.budget.sum` when its `period` is `WEEK`), and the
strategy scalars `AvgCpa` / `GoalId` / `PayForConversion` / `IsAutoBudget`,
plus `EndDate` alongside the existing `StartDate`. Rows without a strategy
object (e.g. drafts) report all of these as `null`.

**`masters status` — inspect the active browser session with no network call (#862).**

Reports which of `_open_session`'s tiers `masters` commands would currently
use — the CLI's own persistent profile from `masters login` (tier 1.5), a
saved `direct playwright login` session (tier 2), or neither (tier 3,
fresh Chrome-cookie decrypt on every call) — plus the persistent profile's
path/usability and the saved session's existence/expiry (reusing
`direct_cli.browser.store.session_status`, the same read `direct playwright
doctor` already does). Never launches a browser or touches Yandex; unlike
every other `masters` subcommand, `status` is pure on-disk inspection.
Defaults to `text` output like other local reference/diagnostic commands
(`direct playwright doctor`, `trackingparams`). An explicit `--profile-dir`
on the `status` call itself reports tier 1 ("explicit --profile-dir"),
matching `_open_session`'s real precedence: a real `masters` read command
given the same flag always decrypts fresh from that profile, bypassing
tier 1.5/2 entirely — `status` models that override instead of reporting a
tier the real command would not actually use (cycle-review of #864).

**`masters update --add-video-url` — select an already-uploaded video (#812).**

Adds a video to a campaign's "Варианты видео" section by selecting one the
account has already uploaded to some other campaign, instead of uploading a
new local file. Yandex keeps a single account-wide video library shared
across all campaigns, exposed on the video manager modal's "Ваши кампании"
tab.

Live-verified 2026-08-26 (campaign 713234191, throwaway, read-only up to
Cancel — no Save was clicked): selecting a card there
(`VideoSuggestionsEditor.CreativeSourcePanel.USER` →
`SuggestedCreativesContainer.SuggestedCreative.Select.<url>`) immediately
moves it into the modal's `SelectedCreativesGrid` — no async upload-processing
wait needed, since the video already exists server-side. The 2-video cap is
enforced client-side: selecting a 3rd disables `VideoSuggestionsEditor.Save`
and changes its label to "Выбрано больше 2 видео", the same Save button the
upload flow uses. Mutually exclusive with `--add-video` (and `AddVideoUrl`
with `AddVideo` in `--from-file`/`--masters-json` batch rows).

`--add-video`'s own file-upload sequence remains **NOT LIVE-VERIFIED**
(issue #812's original ask) — only the surrounding modal's DOM was confirmed
live in #811; a real `set_input_files` upload was never attempted on this
account.

Requesting a URL already present in the campaign's video set is a safe
no-op — the library tab's Select control is a TOGGLE, not an idempotent
"ensure selected" button, so a blind click on an already-selected card
would have deselected it and Save would have persisted that as a removal.
`--add-video-url` now checks the current set first and returns without
opening the modal when the video is already there, and correctly reports
no change was made (no `AddedVideoUrl` in the JSON output, no false "did
not save as requested" from the post-save verification pass).

**`direct dictionaries get-retargeting-goals` — domain/app → `ExternalId` (#852).**

Direct Commander can resolve a site address or app name into the
`ExternalId` used by `RetargetingList(Type=AUDIENCE) -> Rules[].Arguments[].ExternalId`,
but `direct-cli` had no equivalent. It calls `getRetargetingGoals`, an
**undocumented/internal v5 method** not declared in the `dictionaries` WSDL
(confirmed live: it is absent from the cached WSDL, no `X-Direct-Commander`
header is required or wanted, and Yandex gives no stability guarantees for
it). `--name` and `--ids` are mutually exclusive and one is required:

```
direct dictionaries get-retargeting-goals --name exist.ru
direct dictionaries get-retargeting-goals --ids 19000000660,19000001592
```

A `--name` search can return more than one goal `Type` for similar names
(e.g. `HOST` and `APPLICATION`) — pick the entry with the `Type` your use
case needs. Unblocks `axisrow/yandex-direct-mcp-plugin#168`.

**`direct history get` — read «История изменений» (#837).**

The API has no per-field change journal at all: `changes.checkCampaigns`
reports only `ChangesIn: SELF|CHILDREN|STAT`, `changes.check` returns bare
lists of changed IDs, and Live v4's `GetEventsLog` logs system events
(`BannerModerated`, `MoneyOut`, …). None of them answer "who changed this
field, when, and from what to what" — the question that arises after a bulk
edit silently drops a strategy goal or a Metrika counter.

That history exists only in the web interface, so this is a new browser-backed
group alongside `masters`, sharing its session stack (`--headful`/
`--profile-dir`/`--chrome-profile`, no `--login`):

```
direct history get --campaign-ids 77593206 --categories CAMPAIGN_STRATEGY
direct history get --date-from 2026-07-01 --date-to 2026-08-13 --limit 50
```

A separate group rather than a `masters` subcommand because the section is
account-wide: its records cover ordinary ТГО/ЕПК campaigns, ad groups and ads
as much as Мастера, and `--campaign-ids` is only a filter over that.

Like `masters list` (#639), it does not scrape the DOM — it replays the
section's own data call, `POST /web-api/user-action-log/api`. Live recon
established two things that differ from the campaigns grid: `variables.login`
is required (dropping it returns HTTP 200 with `errors: ["Нет прав"]`, not an
auth failure), while the URL-level `ulogin` parameter is *not* needed — the
opposite of `GridCampaigns`, where one's own login as `ulogin` causes HTTP
401. Filters are applied server-side; results paginate automatically.

Each record carries `Datetime`, `Login`, `ChangeSource`, `Category`,
`EventType` and `CampaignId`/`CampaignName`, with the event's own fields under
`Event`, passed through as-is because it is a union with a different shape per
`EventType`. A dropped strategy goal reads directly off
`Event.oldStrategy.goalId` → `Event.newStrategy.goalId`.

Pagination de-duplicates on `gtid`: the cursor is a timestamp with one-second
granularity, so consecutive pages overlap on records sharing a second. Live
measurement over 2026-07-01..08-13 returned 6877 rows for 3257 distinct
records — an inflation invisible in a two-page check, since the first overlap
landed on page 3.

**`masters update --from-file` / `--masters-json` — update many campaigns in
one browser session (#834).**

`masters update` took exactly one campaign id, so editing 10–20 Мастеров
кампаний meant 10–20 separate CLI processes, each launching its own Chromium
and re-entering Yandex. A live run of 17 campaigns (#829) showed that it is
the repeated re-entry — not the editing — that fails.

Batch mode follows the existing API-command convention (`keywords add`,
#562): a JSONL plan via `--from-file`, or the same array inline via
`--masters-json`, mutually exclusive with each other and with a positional
`CAMPAIGN_ID`, and supported only with `--format json`.

```
direct masters update --from-file plan.jsonl --moderation-statuses
```

```jsonl
{"CampaignId": 713234064, "Headlines": {"1": "Новый заголовок"}}
{"CampaignId": 713231614, "LandingUrl": "https://lp.example.ru/x"}
```

Each row is one campaign: PascalCase keys that mirror this command's own
flags 1:1, with slot numbers and positions **1-based exactly as in
`--headline "2=..."`**. Rows are fully typed-checked before the first save
(the same bounds, enum values and duplicate rules Click enforces for the
flags), so a typo in the last row cannot leave earlier campaigns already
mutated. An unknown key is an error naming the row and the allowed set,
never a silent skip.

Execution notes:

- the whole plan runs over **one** browser session, paced between campaigns
  (`--pacing-ms`, default 1000);
- a campaign that fails is reported with an `Error` and does not stop the
  rest; the command exits non-zero afterwards (#816/#831 semantics);
- if the session goes stale mid-plan it is re-opened once and the run
  resumes from the first campaign that was never saved — **an
  already-saved campaign is never saved twice**;
- `--moderation-statuses` reads each campaign's current statuses after its
  save. Moderation usually has not run yet at that point, so this is a
  snapshot, not a final verdict;
- `--dry-run` validates the plan (including that local image/video files
  exist) and prints what would be applied without opening a browser. It now
  works for a single `CAMPAIGN_ID` too, printing the same report shape.

**`masters get --tracking-params` — read a campaign's UTM string (#824).**

`masters get` never returned `TrackingParams`, either set or empty: the
overview page it reads has no such field at all — "UTM-метки и параметры
URL" only exists on the edit page, behind the "Дополнительные параметры"
spoiler. This left `masters update --tracking-params`'s own result as the
only evidence a save had taken effect, with no independent way to audit a
batch of campaigns afterwards.

A flag on the existing `get`, not a new subcommand — same shape as
`--moderation-statuses` (#814): one more edit-page navigation, merged into
the same result rather than paying for it on every `get`.

```
direct masters get 74736436 --tracking-params
```

adds `TrackingParams` to the result:

- a UTM string is set → the string itself;
- the field is mounted and genuinely empty → `""`;
- the section could not be confirmed readable within the wait budget →
  `TrackingParams` is omitted, rather than reporting a misleading `""`
  (mirrors how the DRAFT overview path already omits an unreadable
  `LandingUrl`).

Reuses `_read_tracking_params`/`_wait_for_utm_section`, the same reader
`masters update`'s own verify path already relies on (#769/#774), so `get`
and `update --tracking-params` agree on what "empty" vs "unreadable" means
for this field. Without the flag, `get`'s output and page loads are
unchanged.

**`masters get --moderation-statuses` — detect per-element moderation
rejections in Мастер кампаний (#814).**

Individual ad elements inside a Мастер кампаний can be rejected on
moderation while the campaign keeps running on its remaining approved
elements — so this shows up in neither `campaigns.get`'s nor `ads.get`'s
`StatusModerate`, and `ads get --image-moderation-statuses` cannot express
it either (that filter is per finished ad, not per element in the wizard's
element pool). Browser-only, like the rest of `masters`.

A flag on the existing `get`, not a new subcommand: it is another slice of
the same campaign read, so filtering by element type is left to the ordinary
`--format`/downstream tooling rather than per-type flags.

```
direct masters get 713234064 --moderation-statuses
```

adds to each result:

```json
"RejectedElements": [
  {"Type": "image", "Position": 2, "ContentId": "2513371652347967553",
   "Title": "Элемент объявления отклонен",
   "Hint": "Пожалуйста, создайте новый элемент объявления и отправьте его на модерацию"}
],
"RejectedCount": 1,
"CheckedTypes": ["image"],
"UnsupportedTypes": ["video", "headline", "text"]
```

Without the flag `get`'s output and page loads are unchanged.

LIVE-VERIFIED end to end (2026-08-08): campaigns 713234064 (image at
position 2) and 713231614 (position 4) each report exactly the rejection
their DOM shows, and 713234162 correctly reports none.

Detection notes, from the recon in
`tests/fixtures/masters_wizard_edit_moderation.html`:

- The marker is a per-image status button
  (`ImageSuggestionsEditor.CampaignContents.ImageStatus`) carrying ONE
  testid shared by every image, so a rejection is mapped to its image
  positionally; a rejected button drops the `ImageStatusIcon_efficiency`
  class and gains a `dc-Label_color_black-negative`/`svg.dc-Icon_color_red`
  child. That mapping is only trusted while the status-button count matches
  the image count — on any disagreement the rejection is still reported but
  with both `ContentId` and `Position` set to `null`, so no field can name
  an adjacent, innocent image.
- The explanatory tooltip is not in the DOM until a real mouse hover
  (synthetic events do not mount it), so detection uses the class shape and
  never hovers — which is what lets one page load answer for the whole
  campaign.
- `dc-Icon_color_red` is NOT unique to moderation: a video thumbnail's
  `MediaControl` renders the same classes. A page-wide scan reported 5 of
  38 swept campaigns as rejected purely off video controls, so the check is
  scoped inside a status button.
- **NOT LIVE-VERIFIED for video/headlines/texts** — a sweep of all 38
  non-archived Мастер кампаний (~62 videos; every campaign has headlines
  and texts) found 2 rejected images and zero rejected
  videos/headlines/texts, and no status affordance exists in those
  sections' markup at all. That cannot distinguish "Yandex renders no such
  marker" from "nothing of that type is rejected right now", so those types
  are reported in `UnsupportedTypes` rather than implied clean.

### Docs

**`masters` images (Мастер кампаний) — live-verify testids and the batched
multi-file upload primitive (#648, Этап D follow-up).**

Live re-recon (2026-08-08, DRAFT campaign 713234191) against everything
`masters update --image` / `masters adimages get/add/delete/set` (#670,
#672, #673, #675-#677) depends on:

- Every `ImageSuggestionsEditor*`/`ImageSuggestionsEditorModal*` testid
  constant in `direct_cli/browser/masters.py` matched the live DOM exactly
  — no corrections needed. Unlike `--add-video`/`--remove-video` (#806),
  whose testids were pure by-analogy guesses later found wrong live
  (#811), images' testids were already live-confirmed at #670's original
  recon and remain accurate.
- `_apply_image_operations`'s previously "not live-verified" risk —
  uploading multiple files via a single `set_input_files([path1, path2])`
  call — now IS confirmed live: Yandex's modal panel grew from 3 to 5
  selected images after one such call with two valid images. The function
  still issues one `set_input_files` call per path (kept for per-file
  error attribution), not because batching was found broken.
- Also observed live: Yandex's upload endpoint (`POST /web-api/uac/content`)
  rejects a too-small synthetic image with a plain HTTP 400 and no
  distinguishing toast text — a genuine per-image server-side validation,
  not a selector/testid problem.
- No "add a new slot" affordance exists beyond what `masters adimages
  add`/`set` already implement (#675-#677) — a genuine variable-length
  add/remove for images already ships as that dedicated command group
  rather than `masters update --add-image`/`--remove-image` flags, a
  deliberate design split made when #670 scoped point-replacement only
  (`--image`) and #675-#677 later filled in add/delete/set as their own
  vocabulary — see those issues' own scope sections. No new CLI flags
  were added by this change.

All real-page interactions in this recon pass were abandoned via the
modal's Cancel button (never Save) — the campaign's saved image set is
confirmed unchanged before and after.

**`masters counters get` — read a Мастер's linked Metrika counters (#842).**

Sibling of `masters targetactions get`/`masters audience get`, and the missing
half of the target-action story: a goal can only be added from a *linked*
counter's goals, so "`--add-target-action` can't find the goal" and "no counter
is linked at all" used to look identical from the CLI.

```
direct masters counters get 713234204
```

Each entry carries the raw tag `Text` plus the `CounterId`/`Domain` parsed from
it. `SectionPresent` disambiguates the empty case: `false` means the "Счетчики
Яндекс Метрики" block is not on the page at all (see #843 below), `true` with
`Count: 0` is the genuinely counter-less campaign.

Two read hazards found live and guarded against, both of which make a
single-sample read confidently wrong rather than merely early:

* The block is briefly present in the initial render and is **unmounted** once
  the form settles on a `max-clicks` campaign (measured on 74736436: `block=1`
  at t+0, `block=0` from t+3s) — the mirror image of this module's usual
  hydration races, where absence is the transient state.
* A linked tag's own text hydrates in two stages — `"72112213"` at t+0, then
  `"gc.ksamata.ru • 72112213\n30 целей"` from t+4s. The early value has no
  separator, so it parses to `CounterId: null` even though the id is right
  there.

Both are handled by polling for a *stable* reading, mirroring
`_wait_for_target_actions_settled`.

### Fixed

**`masters login` — no more visible blinking probe tab next to the login
form (#858).**

`login_persistent_session` (`direct_cli/browser/session.py`) detected a
completed manual login by keeping a second, visible tab open in the same
browser window and re-navigating it to the campaigns grid once a second
(`probe.goto(GRID_URL)` + HTML marker scans in a loop) until the session
appeared or the timeout hit. Next to the form the user was typing into, that
tab blinked/reloaded every second with no explanation — the motivation (never
navigate the page the human is typing into, so a half-filled form or a pending
2FA prompt is never wiped) was right, but the mechanism was both noisy UX and
a heavyweight way to ask "is there a session cookie yet".

The wait now polls the shared cookie jar instead: `context.cookies()` is read
every second for Yandex's SSO session cookies (`Session_id`/`sessionid2` —
the same jar `_chrome_crypto` copies out of Chrome to authenticate a fresh
context, so their presence *is* the Direct session). No navigation and no
second tab happen while the user is still typing. Only when a session-cookie
signature appears (or changes after a rejected attempt — a stale
`Session_id` left in a reused profile does not re-trigger the probe every
second) is a short-lived probe tab opened for a single verification
navigation, running the same fail-closed checks as before (`commit`
navigation per #686, marker poll per #692, captcha and login-page content
scans) on the full marker budget rather than a 1s slice, then closed. The
page the human is typing into is never navigated, exactly as before.

Verification outcomes are now a tri-state: authenticated (login recorded,
command exits), login-page-served (conclusive "jar does not add up to a valid
session" — wait for different cookies), or inconclusive (unrendered page,
retried next tick). The one-shot verification's navigation reuses #865's
`_goto_with_network_retry` unchanged: a transient network-layer abort
(issue #857's `net::ERR_ABORTED` on a flaky VPN) is retried in place, and a
connection that stays dead fails as `BrowserNetworkError` — never mistaken
for an auth problem. A browser/context that dies mid-wait (crash, or the
user closing the window to abort the login) fails fast with a clean "run
`direct masters login` again" error instead of a raw PlaywrightError
traceback — every call such a death can break is CDP-only, so retrying it
until the timeout could never succeed (review of #858). The session-cookie
signature also rejects look-alike domains (`notyandex.ru`) that a bare
`endswith("yandex.ru")` would have accepted.

**`masters` status parsing — read the header status element, not the whole
page body (#848).**

`masters archive`/`suspend` refused to act on campaign 107705868 with
`Could not determine current status … (unrecognised status text) — refusing to
click blind`, while the same error's own diagnostic reported the page's
`CampaignHeader.ActionButton.stop` ("Остановить кампанию") as present and
enabled — i.e. the campaign was plainly ACTIVE. The refusal itself is correct
behaviour (never click blind), but it left the campaign unreachable by every
lifecycle command.

`_read_status_text` matched four fixed Russian phrases as substrings of
`inner_text("body")` — the entire page. Live recon 2026-08-14 established that
`CampaignHeader.Status` carries the status verbatim in *every* state, not just
DRAFT as this module's older comments assumed: confirmed on real campaigns as
"Кампания активна" (713234142), "Кампания остановлена" (107705868) and
"Кампания в\xa0архиве" (100571135). The parser now reads that element first and
falls back to body text only when it is absent or unrecognised.

Matching the header node also removes the substring-over-everything failure
mode: the dashboard renders free-form moderation prose that mentions the
campaign (confirmed live on 713234142: "…Кампания запущена из\xa0прошедших
модерацию элементов объявления"), so which status won depended on which
unrelated banners happened to be rendered. Marker comparison is additionally
normalised over case, U+00A0 and collapsed whitespace, so a marker can no
longer silently never match over an invisible character — a pitfall that had
already cost a full debugging pass twice (#704, #730).

Unrecognised text still returns `None`, so the refuse-to-click-blind guard is
unchanged.

**`masters update --add-metrika-counter` — read the suggestion popup at all,
and accept a bare counter id (#846).**

The counter autocomplete could never match anything, for any input. The option
search was scoped to `[data-testid="MetrikaCountersTagGroup.editor.listBox"]`,
but no element carries that testid: live recon (campaign 74099856) found the
suggestions are portalled into a `dc-Popup` under `<body>` — outside the editor
subtree entirely — and the `…editor.listBox` string appears only as the *prefix*
of each option's own testid, `…editor.listBox.{counter id}`. The locator
resolved to zero elements, `get_by_role("option")` under it always counted 0,
and every add timed out.

The timeout was reported as "No suggestion exactly matching {text} appeared",
which blamed the caller's text for a selector bug — the operator in #846 spent
three attempts (bare id, domain, full `label • domain • id` line) trying to
respell a value that was never being compared against anything.

Options are now located directly by that testid prefix, and because the testid
carries the counter id, `--add-metrika-counter` accepts the **bare numeric id**:

```
direct masters update <id> --promotion-goal max-conversions \
  --add-metrika-counter 72112213
```

The id is matched against the option's own id, never as a substring of the
display text, so a short id cannot silently select a counter whose label or
domain merely contains those digits. The full suggestion line still works. This
closes the round trip with `masters counters get`, whose `CounterId` can now be
passed straight back in — its tag text (`gc.ksamata.ru • 72112213`) has a
different shape from the suggestion (`Ксамата Директ • gc.ksamata.ru •
72112213`) and never could be.

Both failure messages now diagnose rather than accuse: a non-match lists what
Yandex actually offered, and an empty list points at account access to the
counter, since the search runs server-side on partial input (typing `7211`
surfaces the full suggestion).

Live-verified end to end on campaign 74099856: the counter links, its tag
renders, and the "Счетчик отсутствует" warning under «Целевые действия» clears.
That recon was deliberately not saved.

**`masters counters get` — stop reporting an unstable `SectionPresent` (#846).**

The same campaign could report `SectionPresent: true` in one run and `false` in
the next with no update in between. `_metrika_counters_section_present` already
polled for a *stable* answer rather than trusting one sample — the block is
briefly rendered at t+0 on a max-clicks campaign and unmounted once the form
settles (~t+3000ms live) — but its stability window was calibrated shorter than
the transient it guards against.

At 500ms × 3 ticks the loop settles after 3 samples spanning 2 gaps, ~1.0s: it
certified "stably present" a full 2 seconds *before* the unmount. Whether a run
saw `true` or `false` came down to how the poll ticks happened to line up
against the flip.

The window is now 500ms × 8 (~3.5s of agreement) against its own 8s budget,
rather than borrowing the autocomplete's 5s. The budget must exceed *flip +
window*, not just the window, because the run of agreement only starts after
the flip — at 5s the max-clicks case never settled at all and reached the right
answer only through the "report the last read" fallback, which is not a
property worth depending on. Both outcomes now settle deliberately:
max-conversions at ~3.5s, max-clicks at ~6.5s.

The presence locator is also re-resolved per sample instead of once before the
loop. Playwright locators are lazy and re-query on each `count()`, so this was
not itself the live bug, but a loop whose entire purpose is watching the DOM
change should not depend on that implicitly.

Regression tests model the live timeline against the fake clock and fail on the
old constants.

**`masters update` — apply Metrika counters BEFORE target actions (#844).**

`update_master` linked counters ~200 lines *after* it added target actions, so
`--add-metrika-counter` together with `--add-target-action` in one call was
impossible by construction: the "Добавить" popup only lists goals belonging to
an already-linked counter, so the goal was looked up against the counter set as
it stood before the counter was attached, and the call failed with "Could not
find goal N in the 'Добавить' target-action popup".

This is an ordering bug, not a hydration race — waiting longer at the old
position never helped, because the counter simply was not linked yet.
Live-confirmed on campaign 74736436: the same call that used to fail now links
the counter and adds the goal, and the restore path

```
direct masters update <id> --promotion-goal max-conversions \
  --add-metrika-counter "…" --add-target-action "<goal_id>=150"
```

completes end to end — which matters because none of its three parts can be
applied on their own (`max-conversions` will not save without a goal, and a goal
cannot be added without a counter).

**`masters update --add-metrika-counter` — name the promotion-goal
precondition instead of blaming markup drift (#843).**

The command failed with "Could not click the 'Счетчики Яндекс Метрики' launcher
button — Yandex may have changed the page's markup", sending the operator
hunting for a drifted testid that had not drifted. Live recon confirmed the
selector is correct and the section simply does not exist yet: on campaign
74736436 (goal `max-clicks`) both the launcher and the whole
`MetrikaCountersBlock` settle to absent, and both mount once the goal is
switched to `max-conversions`. The error now says so and names the fix — pass
`--promotion-goal max-conversions` in the same call, since it is applied before
counters.

**`masters update --promotion-goal` — retry a swallowed dropdown click, and
report Yandex's own rejection text (#840).**

`--promotion-goal max-conversions` failed with "Could not find the 'Максимум
целевых действий' option in the 'Цель продвижения' dropdown — Yandex may have
changed the page's markup" on campaigns whose markup had not changed at all.
Live recon (campaign 74736436) confirmed the heading, the trigger XPath and
the `CampaignTargetSelect.TargetSelect.ListBox.INVOLVED_CONVERSION` testid all
still match; instrumenting a failing run found the real cause — the same
menu-trigger hydration race as #723/#725. The trigger already matched
(`count=1`) while un-hydrated (`aria-expanded=None`, empty `inner_text()`), so
Playwright's actionability check passed, the click landed on a node with no
React handler attached, and nothing opened. Because the option rows exist in
the DOM only while the dropdown is open, the follow-up `option.click()` then
misreported a hydration race as a markup change. `_set_promotion_goal` now
opens the dropdown through `_click_and_wait_for_popup` (retrying the open),
like the other menu/modal triggers in this module.

Saves refused by Yandex's client-side validation are also no longer reported
with a generic "Yandex may have rejected the value". `update_master` now reads
the inline error text before `_verify_saved`'s reload discards it and quotes it
back — closing the follow-up the module docstring's "Save verification"
paragraph had left open. On a campaign with no Metrika goals, switching to
`max-conversions` is refused outright (the save request is never sent), and the
error now names why: "Добавьте хотя бы одну цель для сайта, чтобы создать и
запустить кампанию." Note that the "Счетчики Яндекс Метрики" section itself
only renders once the promotion goal is `max-conversions`, so a campaign that
lost both needs the counter, the goal and the promotion goal set in one call.

**`masters launch`/`masters update --launch` — diagnose an empty "Целевые
действия" table instead of a generic redirect timeout (#823).**

Yandex silently refuses to save/launch a DRAFT campaign with no Яндекс
Метрика conversion goal ("Добавьте хотя бы одну цель для сайта, чтобы
создать и запустить кампанию") — same failure mode `create_master` already
diagnoses (#777), but the edit page's launch/save-as-draft click
(`_click_draft_terminal_button`, shared by `launch_master` and
`update_master --launch`) previously only reported the generic "Yandex did
not redirect away from the edit page" message on timeout, with no clue as
to why. Neither terminal button ever gains a disabled/`aria-disabled`
marker in this state, so a caller had to rediscover the root cause by hand
each time (live-reported in #823: a cloned Мастер кампаний whose landing
URL was then changed via `masters update --landing-url` lost its inherited
goals, and `masters launch` failed identically on three consecutive
attempts, including `--headful`).

On timeout, `_click_draft_terminal_button` now re-reads the "Целевые
действия" table (reusing `_wait_for_target_actions_settled`/
`_read_target_actions_or_none`, the same reader `create_master`'s pre-click
gate uses — confirmed to be the identical widget on both pages) and raises
a specific error naming the empty goals table when that's the cause,
falling back to the original generic message otherwise. This diagnosis
itself polls for up to another ~25s after the original redirect deadline
already elapsed, so a merely-slow (not stuck) Yandex redirect can land
*during* the diagnosis; `page.url` is re-checked immediately before each
`raise` so a redirect landing mid-diagnosis is treated as success rather
than reported as a false failure on an already-successful, no-rollback
launch/save (cycle-review PR #826, Codex).

The suggestion-text format (`"{label} • {domain/path} • {numeric counter
id}"`) and the read-back tag-display format (`"{domain} • {numeric
counter id}\n{N} целей"`) aren't guaranteed to have identical whitespace
around the id token on both sides — e.g. a trailing space before the
newline in the tag-display format. The extracted identity is now
`.strip()`-ed when non-empty before being returned, so
`_verify_saved`'s `Counter` comparison no longer reports a false
save-mismatch for an `--add-metrika-counter` that actually succeeded. The
existing empty/whitespace-only fallback behavior (return the original
text unchanged when there's no real id) is unchanged.

Cycle-review round 2 (Codex): stripping is only applied when the result
is a genuine numeric id (`.isdigit()`) — real counter ids are numeric.
A stripped non-numeric token falls back to the unstripped original, so
two malformed non-numeric inputs that differ only by surrounding
whitespace (e.g. `"Label A •  foo "` vs `"Label B • foo "`) still don't
collapse to the same identity, preserving the function's documented
"malformed inputs must not silently match" invariant.

**`masters update --add-video`/`--remove-video` — corrected guessed video
upload-modal testids to their real values (#788 follow-up to #806).**

PR #806 shipped `--add-video`/`--remove-video` with the upload modal's own
DOM (its testid, file-input testid, Save button testid) modeled purely by
analogy with `--image`'s modal — explicitly flagged NOT LIVE-VERIFIED. Live
read-only recon (2026-08-07, campaign 713234191: opened the modal,
inspected its DOM, clicked Cancel — no upload, no Save) found three of
those guesses were wrong:

- Modal testid: `VideoSuggestionsEditorModal` (guessed) →
  `VideoSuggestionsEditor.Modal` (real)
- File input testid: `VideoSuggestionsEditorModal.UploadZone.filePicker`
  (guessed) → `VideoSuggestionsEditor.UploadZone.FileUploader.FileUploaderInput`
  (real)
- Save button testid: `VideoSuggestionsEditorModal.Save` (guessed) →
  `VideoSuggestionsEditor.Save` (real)

Also widened `_VIDEO_UPLOAD_SUFFIXES` from the guessed `{.mp4, .mov, .avi}`
to `{.mp4, .webm, .mov, .flv, .avi}`, matching the file input's real
`accept="video/mp4,video/webm,video/quicktime,video/x-flv,video/avi"`
attribute read live. Confirmed the modal's UPLOAD tab is active by default
(no extra tab click needed before `set_input_files`) and that it has a
working `VideoSuggestionsEditor.Cancel` button PR #806 never modeled.

**Still NOT LIVE-VERIFIED**: an actual file upload was never attempted (no
rollback available on this account), so the upload-then-poll-then-Save
sequence itself, and whether `--remove-video`'s click commits without a
page-level Save, remain unconfirmed. See the module comments above
`_VIDEOS_MODAL_SELECTOR` in `direct_cli/browser/masters.py` for the full
before/after correction table.

### Added

**`masters update --add-metrika-counter`/`--remove-metrika-counter` —
"Счетчики Яндекс Метрики" section (#648, Этап C).**

Offline implementation mirroring `--add-audience-tag`/`--remove-audience-tag`
(#681) field-for-field: `--add-metrika-counter TEXT` types into the
section's search input and clicks the matching autocomplete suggestion by
its first line of text; `--remove-metrika-counter POSITION` removes a
counter by its 0-based position via its close button. Testid shapes
(`MetrikaCountersTagGroup.*`) were confirmed via live read-only recon
(2026-08-06, campaign 713277109) covering the DOM before and immediately
after opening the section's editor.

**`--add-metrika-counter`'s expected text CONFIRMED LIVE** (2026-08-06, via
a read-only recon pass against a real Chrome session — separate from the
Playwright/Chrome-for-Testing browser this module normally drives): a
suggestion's accessible text is one line shaped `"{label} • {domain/path}
• {numeric counter id}"` (e.g. `"Ксамата • yandex.ru/maps • 88834924"`).
Typing just the label is enough to surface the right suggestion
interactively, but this flag needs the WHOLE string for the exact-match
lookup to succeed.

**Still NOT LIVE-VERIFIED**: whether `match.click()` actually commits the
counter into the list and whether that persists through a save — the recon
session closed the suggestion popup with Escape and reloaded the edit page
without saving, specifically to avoid mutating this production campaign's
counter set. See the `_add_metrika_counter` docstring in
`direct_cli/browser/masters.py` for details, including a possible
"leftover text after Escape" gap discovered during the same recon (mirrors
issue #796's target-action price popup). Treat add/remove itself as an
implementation-by-pattern pending a later live mutation verification pass,
not a confirmed-working feature.

**`masters update --add-video`/`--remove-video` — manage a campaign's video
variants (#648, Этап D).**

The "Варианты видео" section's add/remove is a materially different shape
from `--image`'s point-replacement: a 2026-08-06 recon (a byproduct of an
unrelated sitelinks recon pass, campaign 713277109) found the per-video
remove control (`VideoSuggestionsEditor.CampaignContents.CloseButton.
<video_url>`) rendered OUTSIDE any modal, directly on the edit page —
unlike images, where both add and remove only happen inside
`ImageSuggestionsEditorModal`. `--add-video`/`--remove-video` are therefore
a plain add/remove pair (by video URL, not by position), not a synthetic
point-replacement:

- `--add-video PATH` uploads a local video file, appending it to the set.
  Refused once the campaign already has 2 videos (Yandex's own UI states
  "Максимум 2 видео" — NOT independently verified by exceeding it).
- `--remove-video URL` removes one video by its exact URL (repeat for
  multiple). There is no CLI command yet to list a campaign's current
  video URLs.
- New browser-layer primitives: `_read_videos`, `_wait_for_videos_editor`,
  `_open_videos_modal`, `_add_video`, `_remove_video`,
  `_verify_video_mismatches` (`direct_cli/browser/masters.py`).

**Honesty note on live verification:** only the section itself
(`VideoSuggestionsEditor`), its open button, and the per-video close
button's presence outside the modal are confirmed live. The (assumed)
upload modal's own markup — including whether it is really called
`VideoSuggestionsEditorModal`, its file input, and its Save button — is
**pure analogy with the images modal, with zero live confirmation**. The
close button's CLICK EFFECT (does it really remove the video immediately?)
is likewise unverified — only its presence in the DOM was observed. See
the module comments above `_VIDEOS_SLOT_COUNT` in
`direct_cli/browser/masters.py` for the full confirmed-vs-assumed
breakdown before relying on this against a real account.

**Preflight fix (cycle-review round 1):** because `--remove-video`'s close
button commits directly on the edit page with no Save gate of its own —
unlike images, where remove+add both happen inside a modal and an
abandoned modal means nothing was mutated — a multiple `--remove-video`
batch now validates every URL (duplicates and unknown URLs alike) against
the pre-mutation snapshot up front, before clicking anything. A single
invalid or repeated URL used to let earlier, valid removals in the same
batch already execute before the error was raised. `_add_video`'s failure
messages no longer unconditionally claim "the video set has NOT been
changed" when one or more `--remove-video` removals already ran earlier in
the same `masters update` call.

**Wording fix (cycle-review round 2):** the round-1 message above still
overclaimed certainty it did not have — it asserted prior removals
"already ran and are NOT affected by this failure", but whether
`--remove-video`'s close-button click actually commits without the page's
own Save is itself unverified (see the honesty note above). The message
now says the removals ran but their commit status is unconfirmed, and
tells the user to verify manually. The upload-landing timeout message is
similarly softened: it polls the same page-level video list
`--remove-video` uses, not a modal-internal list (unlike images, which
have a confirmed-live modal-internal list precisely because the page-level
one only updates on Save) — if videos behave the same way, this poll can
never succeed, and the error message now says so instead of implying only
"processing" was slow.

**`masters delete` — remove a DRAFT Мастер кампаний campaign (#782).**

A DRAFT campaign was previously a one-way door: its overview page has no
"⋮" menu (#660), so `masters archive` refused it correctly, and the only
documented route out was launching the draft — spending real money — purely
to gain access to archive. #777's own live verification left exactly this
kind of orphan behind (campaign 713337891), with no way to clean it up.

Live recon found the campaigns **grid's own row menu** — a separate menu
from the overview page's — does offer "Удалить" for a DRAFT row, confirmed
against 713337891 (which the recon itself deleted, removing that orphan
from the account for good). #633's earlier conclusion that Мастер кампаний
has no delete anywhere predates DRAFT support (#668) and evidently only
checked non-DRAFT rows; that conclusion stands unchanged for every status
other than DRAFT.

- New `masters delete <campaign_id>` command: refuses anything but DRAFT,
  pointing at `masters archive` instead. Verifies the campaign is actually
  gone (via `fetch_masters_list`, `status=all`) before reporting success.
- **Unlike every other `masters` mutation, Yandex shows NO confirmation
  dialog before deleting** — the campaign is gone the instant the click
  lands. `masters delete` therefore always asks its own confirmation first:
  interactively by default, or `--yes` to skip the prompt non-interactively
  (required when no TTY is attached, mirroring `masters login`'s own
  interactivity guard).
- Registered `masters.delete` as `DANGEROUS`/manual-only in
  `smoke_matrix.py`, same rationale as `archive`/`suspend`/`resume`: no API
  surface, no `--sandbox` equivalent, irreversible.

**`masters delete` now reaches a DRAFT row buried outside the grid's
initial render window (#791).**

The campaigns grid is a virtualized SPA (#639/#671) — `delete` needs the
target row's DOM node to click its menu, and a row outside the grid's
currently-rendered viewport was previously absent from the DOM entirely,
with no way to make it appear: `scroll_into_view_if_needed()` only acts on
a node that has already resolved, and cannot make an unrendered one exist.

Live recon found the grid's virtual-scroll container (a `[data-testid^=
"Grid.Row-"]` element's closest scrollable ancestor — located structurally
at runtime, never by a hardcoded CSS-modules class, which Yandex's build
regenerates on every deploy) responds to a directly-assigned `scrollTop`
plus a synthetic `scroll` event, the same as a real user scroll would.
`delete_master` now drives this container one `clientHeight` at a time
until the target row appears, before falling back to the existing
`scroll_into_view_if_needed()`/trigger-click retry loop unchanged. Live-
verified end-to-end 2026-08-06: a fresh DRAFT campaign (713356270) placed
outside the grid's initial ~10-row render window by its default
cost-descending sort was reached and deleted successfully.

**`masters delete` hardened against a TOCTOU race and transient verify
errors (#793).**

Code review on #782/PR #784 found two edge cases in `delete_master`
(`direct_cli/browser/masters.py`):

- The DRAFT-only guard was checked once, well before the irreversible
  `DeleteCampaignAction` click — on a shared/agency account, another
  session could move the campaign off DRAFT in that window, and nothing
  re-checked its status right before the click. `delete_master` now
  re-reads the row a second time immediately before clicking and aborts
  ("Not clicking 'Удалить'") if the status changed or the row vanished,
  instead of clicking against an unconfirmed state.
- The post-click verify loop let any transient error from
  `fetch_masters_list` (HTTP 5xx, non-JSON, captcha, mid-poll session
  expiry) propagate immediately, even though the click is immediate and
  irreversible and the campaign is almost certainly already gone. The loop
  now tolerates transient errors and keeps polling until the timeout; if
  every poll still fails, the error explicitly states the click already
  landed rather than reading like the delete itself failed.

### BREAKING CHANGES

**`masters` batch commands stream JSONL instead of a pretty JSON array (#866).**

`masters get|suspend|resume|launch|archive` with several campaign IDs used to
buffer every per-ID outcome in memory and print a single pretty JSON array
after the whole loop. A process killed mid-batch (a wrapper's subprocess
timeout — the Yandex Direct MCP plugin runs these with a 180 s default — or
OOM/crash) took every already-applied mutation's report with it: a caller of
irreversible `launch`/`archive` had no way to learn which campaigns had
already changed, and a blind retry re-applied live mutations. Transport-level
sibling of #766/#816, which fixed the in-process cases.

- With `--format json` (the default), each ID's outcome — the resulting row,
  or its `{"CampaignId": ..., "Error": ...}` entry — is printed the moment it
  is known, as one compact JSON object per line (JSONL), with an explicit
  `flush()` after every record. stdout in a non-tty subprocess is
  block-buffered, so without the per-record flush nothing would survive a
  kill; on POSIX `subprocess.run` attaches the flushed partial stdout to
  `TimeoutExpired`, so wrappers (and the plugin's
  `CliTimeoutError.partial_stdout`) can now reconcile a partial batch without
  any plugin-side change.
- **Migration:** parse stdout line-by-line instead of as one JSON document
  (`for line in stdout.splitlines(): json.loads(line)`). Single-ID output
  remains a single JSON object (one line, still `json.loads`-able whole); a
  zero-ID batch prints `[]`. An empty batch keeps `json.loads`-compatibility
  for that case only.
- `_with_session`'s stale-session self-heal re-runs the whole operation, so
  IDs completed before the auth failure appear once per real attempt — every
  line is a genuine outcome, and the trailing lines are the final attempt's.
- `--output` gets the same per-record durability: the file is opened once and
  each record is written+flushed into it as its ID completes (previously a
  single pretty array written at the end).
- Non-JSON formats (`text`/`table`/`csv`/`tsv`) are unchanged — consolidated
  end-of-run output; they are human-readable reports, not machine streams.

**`masters add` now requires `--add-target-action` (#777).**

`masters add` previously could not create a campaign at all. Yandex's create
form requires at least one Яндекс Метрика conversion goal, `create_master`
had no way to set one, and the rejection is **silent**: live recon (#744,
2026-08-06) filled the form correctly, clicked "Сохранить как черновик", and
watched `page.url` for 48s — no redirect, no campaign, while both terminal
buttons kept reporting `visible=True`, `enabled=True`, `aria-disabled=None`.
There is no DOM signal distinguishing "rejected" from "still working".

- New required option `masters add --add-target-action "goal_id=price"`
  (repeatable). Deliberately the **same flag name and syntax** as
  `masters update --add-target-action` rather than a new spelling for the
  same concept, per the project's no-legacy-aliases rule. Goals are
  identified by numeric Metrika goal id, never by display name — consistent
  with every other target-action entry point in the module.
- Required at the Click level (`required=True`), not validated after the
  fact: the live evidence says a create without a goal cannot succeed, so
  failing before a browser is even launched beats a ~48s silent-rejection
  timeout. `create_master` enforces the same invariant with a `ValueError`
  for direct API callers.
- The price is mandatory, as it already is on `masters update`. On the edit
  page a newly added row's price input starts empty and Yandex rejects
  saving it that way; on the create page it instead arrives **pre-filled
  with a Yandex suggestion** (observed: "160"). Neither is a documented
  default, and publishing a CPA the caller never chose is worse than
  requiring one, so both paths overwrite it.
- **Migration:** add `--add-target-action "<metrika_goal_id>=<price>"` to
  existing `masters add` invocations. `masters targetactions get` lists the
  goal ids available on an existing campaign; on the create page the goals
  come from the Metrika counter Yandex auto-discovers from the landing
  page's domain, so a domain with no counter installed cannot be used.

Live recon of the create page (2026-08-06) settled #777's open question:
the create page renders the **same** `TargetActionsSection` widget as the
edit page, with the same `AddTargetAction.{category}.{goal_id}` popup
options and the same resulting
`TargetActions.{category}.{goal_id}[.PriceInput|.CloseButton]` row testids —
so `_add_target_action` is reused wholesale rather than duplicated. Exactly
one testid differs: with an empty table the create page renders its
"Добавить" trigger as `TargetActions.OTHER.AddTargetButton`, without the
`MiniGrid` segment (confirmed live that it switches to the edit page's
`MiniGrid.AddButton` form once a first row exists). `_add_target_action`
now tries both.

Trying both triggers has a cost that had to be paid for explicitly (review
of #779, found independently by both reviewers): clicking the trigger that
is *not* on the current render is the expected path, not an error — and
with no explicit `timeout=`, Playwright charges its **30s default**
actionability auto-wait for each miss. Since the create page's table always
starts empty, the populated-table trigger tried first was absent on every
single `masters add`, adding a guaranteed ~30s stall to the happy path and
multiplying to minutes in the documented no-goals-offered failure case
(5 attempts × 2 triggers). Both trigger clicks are now bounded by
`_POPUP_APPEAR_TIMEOUT_MS`, and the attempt order is picked from the
table's current row count so the empty-table create path goes straight to
the trigger that exists. The order is only a hint — both are still tried,
so a stale or mid-hydration count costs at most one bounded click. The
offline harness could not have caught this on timing alone: the fake
locator raises instantly for an absent selector, so the production cost
never surfaces as a slow test — the same structural blind spot `_clock.py`
documents for poll deadlines. The tests therefore assert on the `timeout=`
argument itself.

Bounding that click also made a new failure mode reachable, and the error
message had to follow (review round 2). "The trigger is present but never
became clickable in time" now lands in the same exhausted-retry branch as
"the goal isn't on offer" — and the message blamed the Metrika counter,
the promotion goal, or changed markup for both. On a slow render (this
section is documented to hydrate for seconds) that sends the user to audit
a setup that is fine, the exact opposite of the "precise error over opaque
timeout" rule this PR exists to uphold. The branch is now split by whether
any attempt actually got a trigger clicked: if none did, the error names
the click bound and the hydration race and suggests a re-run; if one did
and the popup still had no matching option, the counter/promotion-goal
diagnosis stands, since that one was genuinely observed rather than
inferred.

`create_master` also gained a **pre-click gate** for the goals, mirroring
the existing headline/text gate: the table is read back before the terminal
button is clicked, and a missing row or a price that did not stick aborts
*before* anything is published. This is the one field whose absence Yandex
punishes by silently swallowing the click, so there is no "afterwards" in
which to observe it. The returned result now includes `TargetActions`.

**Live-verified end to end (2026-08-06).** With the goal requirement
satisfied, a `--draft` create was accepted by Yandex and produced campaign
713337891 — the first create this CLI has ever completed. That settles
**#744**: the terminal click *does* redirect, and the id is read straight
off it, exactly as modelled on `copy_master`. The id was cross-checked
against a grid diff (79 rows → 80, the single new row being 713337891,
status `DRAFT`) so it is a real campaign id rather than a URL-parsing
artefact, and the goal was confirmed to have persisted server-side by
re-reading it from a separate page (goal 236386933 at price 150).

**Still open — deliberately not exercised:**

- The `--launch` leg. It shares `_click_terminal_button` and the same
  redirect with `--draft`, but it publishes live advertising with no
  rollback, so it was not run to tick a box.
- **#776** (region widget on a LAUNCHED campaign) consequently stays
  blocked: checking it requires a launched campaign, which is the same
  irreversible publish.
- The test campaign 713337891 **could not be archived** at the time and
  remained a DRAFT on the account. `masters archive` refused it correctly:
  a DRAFT's overview page has no "⋮" menu (#660), and the only route to
  archiving was to *launch* the campaign first. Spending real money to tidy
  up a test was the worse trade — this is what led to #782 (`masters
  delete`, see the "Added" section above), which found and used the
  campaigns grid's own row menu to remove 713337891 for good instead.

**`masters add` now requires `--weekly-budget` (#796).**

Live recon (2026-08-06/07, ksamatadirect account, 5+ repro attempts) found
the **exact same silent-rejection shape** #777's `--add-target-action`
requirement above already documents, just for a different field: Yandex's
create form refuses to submit without a weekly budget, and refuses
*silently* — no error is visible anywhere in the DOM before the terminal
button is clicked. Only AFTER the click does a
`[data-testid="BudgetWithSuggest.ErrorMessage"]` element appear, reading
"Не задан недельный бюджет". A full network trace of the click confirmed
the click handler DOES run (its own analytics beacon,
`yandex.ru/clck/click/.../path=submit.campaign.save`, fires), but no
create/save request is ever sent to Yandex's backend — so an unset budget
previously surfaced only as `_wait_for_created_campaign_id`'s opaque
redirect-timeout error, indistinguishable from a markup change or a
genuine network problem.

- New required option `masters add --weekly-budget <amount>` (account
  currency). `create_master`'s `weekly_budget` parameter changes from
  `Optional[int] = None` to a required `int` — a **breaking change** for
  any direct API caller, mirroring `target_actions`'s own #777 change.
- **Migration:** add `--weekly-budget <amount>` to existing `masters add`
  invocations. The result dict's `WeeklyBudget` key, previously present
  only when the flag was passed, is now always present.

Live-verified end to end (2026-08-07): with the budget passed, a `--draft`
create was accepted by Yandex and produced campaign 713359607, confirmed
via a grid diff (79 rows → 80).

An initially plausible but ultimately **unrelated** finding from the same
investigation: `_set_target_action_price`'s price-input click leaves a
separate "Поиск" search/autocomplete combobox open (confirmed live: up to
24 `[role="option"]` elements stay in the DOM), never closed by
`_add_target_action`/`create_master` before this fix. Closing it alone
(via a click on the "Целевые действия" section's own heading —
`page.keyboard.press("Escape")` does NOT close it, confirmed live) did
**not** fix the create failure on its own; the popup fix is kept as a real,
live-confirmed defensive improvement (`_close_target_actions_search_popup`),
not because it was this issue's root cause.

**Added — `masters update --clear-headline`/`--clear-text` (#786, Этап B follow-up):**

`masters update --headline`/`--text` (#665) can only *replace* an existing
headline/ad-text variant — an empty replacement is refused, since it is
indistinguishable from a delete request to the post-save verification (both
would re-read the slot as `""`). Deleting a variant was tracked as a
separate follow-up rather than folded into that flag; this closes it.

- New repeatable `--clear-headline`/`--clear-text` options, taking the
  variant's 1-based slot number (same numbering as `--headline`/`--text`).
  Clicks the slot's own `.clear` button (`CampaignTitles{N}.clear`/
  `CampaignTexts{N}.clear`), confirmed live alongside the `.textarea`
  markup #665 already documented (see
  `tests/fixtures/masters_wizard_edit_stage_b.html`'s "BONUS FINDING").
  Same "click alone isn't proof" post-click commit check as the
  audience-tag add/remove loop (#681): the clear click polls the slot
  until it reads empty and raises before the caller's irreversible save
  if it never does, instead of only catching a non-committing click after
  the fact via the post-save re-read verification (cycle-review finding).
- A slot number passed to both a set flag (`--headline`/`--text`) and its
  clear counterpart in the same call is refused as a `UsageError` — the two
  operations are mutually exclusive per slot, and there is no "set then
  clear" concept on Yandex's side to fall back on.
- Clearing a slot that is already empty is refused too — there is nothing
  there to delete.
- **Still out of scope, and not merely unimplemented:** adding a brand-new
  variant beyond the page's fixed slot count (5 headlines / 3 texts) —
  Yandex's edit page has no "add another" control at all. Per-variant
  *weights* are also out of scope for a different reason: confirmed live,
  Мастер кампаний has no weight/priority UI next to these slots, unlike
  ordinary text-campaign ad variants — there is nothing for a CLI flag to
  set.

**Fixed — `masters add --region-id` crashed with a bare `KeyError: 'GeoRegions'` (#775):**

- `_resolve_region_ids`' ambiguity pre-flight (the second `getGeoRegions`
  call, added by #657) indexed `result["GeoRegions"]` unconditionally.
  Confirmed live 2026-08-06: Yandex **omits the key entirely** when
  `ExactNames` matches nothing — `result` comes back as `{}`, not as
  `{"GeoRegions": []}`. Every `--region-id` run therefore died with
  `✗ 'GeoRegions'` before a browser was ever opened, making the flag
  unusable (`--region "Москва"` was the workaround). Both `getGeoRegions`
  responses are now read defensively, `None` result included.
- Root cause of the empty match: the `ExactNames` round-trip was
  **locale-crossed**. The lookup went through `client_from_ctx`, which
  passes no `language` at all, and the vendored client omits the
  `Accept-Language` header entirely when it is `None` — so the locale was
  left to Yandex, which answered in English. Call 1 resolved 213 to
  `"Moscow"`, and that English name was fed straight back into call 2's
  `ExactNames`. The lookup is now pinned to `language="ru"` — which is also
  the name the Russian-language Мастер кампаний region widget has to match
  downstream, so an unpinned locale was wrong for `_set_region` regardless.
- The ambiguity pre-flight now selects on **`Name`** (substring search)
  instead of `ExactNames`. Confirmed live: `ExactNames` returns **no rows at
  all**, for any spelling, even for a region that demonstrably exists —
  `ExactNames["Москва"]` yields `result == {}` while `RegionIds[213]`
  resolves to exactly that name. Built on `ExactNames`, the check could
  therefore never fire; it was dead code. `Name` does return rows and does
  surface real ambiguity (measured: 97 distinct RegionIds named "Сосновка"),
  and exact matches are filtered from its substring hits client-side so that
  "Новая Москва" cannot make "Москва" look ambiguous.
- A name with no rows is **not** reported. `Name` legitimately returns
  nothing for top-level regions (live: `Name="Москва"` matches only "Новая
  Москва"/"Менеуз-Москва", never Москва itself), so warning there would fire
  on the most common `--region-id` values and train the user to ignore it.
  The real guarantee is downstream regardless: `_set_region` confirms the
  clicked node's `id="region-node-<RegionId>"` equals the requested RegionId
  and refuses before any save click.

**Fixed — `masters update` could report a target-action removal or an audience save as successful while it had not happened (#756, #752):**

Both are the same class of race: the campaign edit page has no positive
"this section finished loading" marker, so every guard so far approximated
completeness with *N consecutive equal reads over a fixed window*. That is a
probability, not a guarantee — a hydration dip lasting as long as the streak
defeats it. Two changes, one structural and one a widening:

- **`--remove-target-action` now verifies against the full expected row set
  (#756).** `update_master` snapshots the "Целевые действия" table's goal-id
  set *before* the mutation, and `_verify_saved` derives the expected
  post-save set (`before - removed + added`) and requires the observed set
  to *equal* it. The previous predicate asked two positive-biased questions
  — "are the added goals present?", "are the removed goals absent?" — and a
  mid-hydration **empty** snapshot answers the removal half "yes" for free,
  so on a pure removal `{}` was a full match. That asymmetry is what made
  every earlier mitigation probabilistic. Comparing the whole set makes an
  empty or partial read fail **closed**, independent of how long the dip
  lasts.
- The baseline snapshot is guarded by more than the same settling streak it
  is meant to transcend: a dip outlasting the streak settles at count 0 and
  reads as a well-formed `[]`, which would under-count the expected set and
  fail a save that genuinely took effect (and the retry would not be
  idempotent — `_remove_target_action` raises on an already-absent row). The
  baseline is therefore additionally required to *contain every goal about
  to be removed* — rows that provably exist, since their close buttons are
  about to be clicked — a positive completeness check rather than another
  timed streak. A baseline failing it degrades to the previous behaviour.
- The snapshot is taken only when a **removal** is requested. A pure add has
  no equivalent positive check (added goals are absent beforehand by
  definition), and its `added_ok` check is already positive-going, so an
  empty dip cannot satisfy it.
- **Stability windows widened (#756, #752).** `_TARGET_ACTION_STABLE_STREAK`
  5→**10** at a 400ms tick (~1.5s → ~4s of agreement, past the ~1-1.5s dip
  observed live); `_AUDIENCE_TAG_STABLE_STREAK` 5→**12** at a 500ms tick
  (~2.5s → ~6s, now comfortably past the ~4s worst-case settle time this
  module's own live recon documents — previously the streak's span was
  *shorter* than that worst case, so a tag count held at a stale 0 could
  settle anyway and `update_master` would go straight on to save an empty
  audience-tag payload over a campaign that actually had tags, silently
  dropping targeting criteria). Settle timeouts raised to keep room for
  several streak attempts.

- **Audience-tag verification now compares an expected multiset, covering
  every audience update shape (#752).** This was two branches, both weak:
  a count-plus-containment check when tags were added/removed, and *nothing
  at all* when they weren't. The second gap is R2-1 — a `--gender`/`--age`/
  `--device` update mutates no tag but still submits the *whole* form, so a
  readiness poll that settled on a stale/empty count could persist that
  emptiness and silently drop every targeting tag, unnoticed. The first was
  the same asymmetry #756 fixed for target actions: a count plus a
  positive-going "are the added tags present?" cannot distinguish *removed
  the requested tag* from *removed a different one* — both leave the same
  count — and on a pure removal it degrades to a bare count check.
  Both are now one check: expected = `before − removed + added` as a
  multiset (the grid has no guaranteed tag ordering, so a reordering is not
  data loss), derived from the pre-mutation baseline. The untouched case
  falls out for free as `removed = added = {}`. `_verify_saved` takes
  `remove_audience_tag_indices` instead of a bare count, since identity
  comparison needs to know *which* positions went.

- **A positive "not ready yet" marker was found for the target-actions dip,
  and is now used ahead of the streak (#756 follow-up).** Live recon (8
  fresh navigations, 5 caught dips) found the earlier "no marker exists"
  conclusion was true only for a *section-scoped* signal — the dip is
  actually a whole-form hydration event (it also disappears/reappears
  `CampaignTitles0.textarea`, the field `_wait_for_edit_form` itself polls),
  gated by a page-level React `<Suspense>` fallback node
  (`[class*="PageFallback"]`). `_wait_for_target_actions_ready` now waits
  for that node to clear *before* running the row-count streak, so a dip
  that's already showing the fallback doesn't have to be absorbed entirely
  by the streak's own tick budget. It is a *sufficient-but-not-necessary*
  optimization, not a replacement for the streak: the same recon measured
  the real content re-committing 0.27–0.65s *after* the fallback node
  vanishes in every one of the 5 caught dips, so the streak still runs
  afterwards regardless of what the fallback wait found. A timed-out
  fallback wait (node never clears, or was never shown at all — 3 of 8
  fresh loads showed no dip) is not fatal; it falls through to the
  pre-existing streak-only behaviour.

**This widening reduces, but does not mathematically eliminate, the race.**
Any fixed window can in principle be defeated by a longer dip, and the
`PageFallback` gate narrows but does not close the residual gap (the
0.27–0.65s post-fallback commit delay is still covered by streak alone). It
remains the only defence for the one case the expected-set check cannot
discriminate — a genuinely *empty* expected final state, where "every row
removed" and "table hasn't hydrated" are the same observation — and for the
audience-tag count, which has no equivalent pre-mutation baseline or known
positive marker.

- **Local review (cycle-review), Codex adversarial pass on this PR — the
  pre-mutation baseline certification itself had a gap (#756 follow-up).**
  The check added above only confirmed the baseline *contained every goal
  about to be removed*; it never confirmed the baseline was *complete* with
  respect to an untouched survivor. A settle streak only stabilizes a row
  **count**, so a baseline that settles on a partial-but-stable read
  (missing a survivor row that never mounted within the streak's window)
  passed certification just as easily as a genuinely complete one — the
  derived expected set then silently omitted the survivor, and a real,
  successful removal was reported as a mismatch. `update_master` now
  additionally requires a **second, independent** settled read (its own
  fresh `_wait_for_target_actions_ready` + row-read acquisition, spaced
  apart in wall-clock time from the first) to agree with the first on the
  full id set before certifying the baseline — narrowing, not closing, the
  same class of dip the rest of this PR already accepts as a residual risk.
  Separately, when certification cannot complete at all (settle timeout, or
  the two reads disagree), verification silently fell back to the weaker
  round-2 predicate with no signal that the stronger guarantee was
  inactive; it now emits a `print_warning` — non-blocking, since a save the
  weaker predicate confirms as correct must still be reported as a success.

**Fixed — `masters suspend`/`resume` never changed the status, and a batch stopped at the first failing ID (#766, #764):**

- Root cause, confirmed live 2026-08-06 against campaign 713277109: **the
  first click on a freshly rendered overview page is frequently a silent
  no-op.** Playwright's actionability checks pass, `.click()` returns
  without raising, and — verified by capturing every request after the
  click — *no network request is issued at all*; React's own click handler
  was not yet attached. Waiting longer cannot fix that state, which is why
  #766's reporter saw a permanent failure across repeated runs, and why the
  60s timeout #758 introduced only made each failure slower. The click is
  now retried (up to `_STATUS_CLICK_MAX_ATTEMPTS`, 4), re-checking the
  status before each attempt so an already-effective click is never
  repeated — the same treatment `_click_and_wait_for_popup` already gave
  the "⋮" menu and the rename modal (#723/#725). The unarchive→SUSPENDED
  leg of `resume` gets the identical loop.
- `_STATUS_CHANGE_TIMEOUT_MS` lowered 60s → **8s**, now a *measured* value
  (#764): across 12 real transitions in two runs, the lag between an
  effective click and the overview page's status text reporting the new
  status was 1.64s–2.28s (mean 1.8s), with no long tail. The old 60s was
  never measuring that latency — it was masking the no-op bug above.
- That measured 8s applies **only after a click**. The separate wait for the
  status element to render at all after navigating — which `resume_master`
  branches on to decide whether to unarchive — keeps the previous 60s under
  its own constant, `_STATUS_HYDRATION_TIMEOUT_MS`. The two are different
  quantities and only the first was measured; sharing one constant would
  have cut the unmeasured wait to 8s, and a slow page could then read an
  archived campaign as "no status yet", skip the unarchive step, and hunt
  for a resume button an archived page never renders — leaving the campaign
  archived behind a misleading "could not find the button" error.
- The retry loop now re-reads the status *immediately before* every retry,
  and treats a vanished button as success when the status already reached
  its target. Both close the same gap: the poll has a deadline, so a click
  that lands but whose status update arrives late used to be followed by a
  second click — which for `suspend` toggles the campaign straight back, and
  for `resume` finds the page has already swapped `.resume` for `.stop` and
  reports "could not find an action button" for a mutation that in fact
  succeeded. The module docstring claimed this check existed; now it does.
- Temporary, off by default: setting `DIRECT_MASTERS_DEBUG_TIMING=1` prints
  to stderr how long each of these waits actually took and how many clicks a
  status change needed, so the remaining unmeasured budget can be set from
  real runs instead of guessed again. A deliberate scaffold — no CLI flag,
  no logging config, one env var read in one place — to be deleted once the
  numbers are in.
- Both action buttons now resolve via live-confirmed stable `data-testid`s
  — `CampaignHeader.ActionButton.stop` ("Остановить кампанию") and
  `CampaignHeader.ActionButton.resume` ("Возобновить кампанию") — instead
  of guessing at Russian labels. The suspend side had been an unverified
  candidate list since #630; both its testid and its label are now
  confirmed. The label candidates are retained only as a fallback, and now
  resolve the enclosing `<button>` before clicking (`get_by_text` matches
  the `<span class="dc-Button__text">` inside it, so `disabled`/
  `aria-disabled` checks were previously being made against the wrong
  element).
- The current status is now polled rather than read once before branching.
  `_goto_overview_page` only guarantees the *title* rendered (#683); the
  status element is a separate render pass, and a single read live-aborted
  a real `masters suspend` with "unrecognised status text" on a campaign
  whose status was readable a second later.
- `masters suspend`/`resume` no longer abort the whole batch on the first
  failing ID (#766): every ID is attempted, each ID's outcome (its row, or
  an `Error` entry) is reported, and the command exits non-zero only after
  printing every outcome. This is the behaviour `launch`/`archive` already
  had (#645); all four now share one `_run_per_id` helper.
- "Could not find an action button" now names both the testid and the
  labels it searched for, and lists the action buttons the page actually
  renders plus the status it reads — so a markup drift, an unexpected
  status, and a half-loaded page are distinguishable without a `--headful`
  re-run.

**Fixed — `masters add` aborted on a form it had filled correctly (#744 live recon):**

- Live recon found Yandex **collapses** the headline/text slot list as it is
  emptied: clearing the last pre-filled headline slot drops the rendered set
  from 5 slots to 1 in a single re-render, so `CampaignTitles4.textarea` is
  gone from the DOM by the time `_add_repeating_values` reaches it. That was
  read as a click failure on a possibly-still-populated slot and aborted the
  whole command — `masters add` could not get past form-filling at all.
- A slot that is **absent** and has **no caller value** is now skipped; a
  slot that is absent but *was* given a value still raises, preserving
  #655's "never silently drop a caller's value" guarantee. The
  obstructed-but-present case #655 hardened against is unchanged.

**Added — `masters add` now returns `CampaignId` and verifies the display region (#744):**

- `create_master` reads the new campaign's ID from the post-click redirect
  and uses it to verify the display region through a real page reload.
- **The create path's redirect is not yet field-proven.** It is modelled on
  `copy_master`'s live-verified redirect (#659) through the identical form
  and button, but the #744 recon could not observe it on a create: Yandex's
  create form requires at least one conversion goal ("Добавьте хотя бы одну
  цель для сайта, чтобы создать и запустить кампанию"), which this command
  cannot set, so the terminal click is silently rejected — `page.url` stayed
  on the create page for 48s and no campaign was created. Both buttons still
  report `visible`/`enabled` with no `aria-disabled` in that state, so there
  is no DOM signal to distinguish rejection from success; the timeout now
  surfaces it as an error instead. Re-confirm once goal support exists.
- `create_master` now returns `CampaignId` (previously omitted for exactly
  that reason), so callers can find what they just created — which matters
  because this operation is irreversible and not idempotent.
- The redirect poll's deadline goes through the injectable `_clock.now()`
  (#767, landed in #770) rather than a raw `time.monotonic()`. #770 merged
  first and removed this module's `import time`, so the collision the two
  PRs flagged for each other resolved here — `TestBrowserPackageClock`
  guards against it recurring.
- `_verify_created` now verifies the display region through a **real
  reload** (`page.goto(WIZARD_EDIT_URL...)` + `_read_until_matches` over
  `_read_region_tags`), mirroring `update_master`'s `_verify_saved`. Region
  was previously not verified at all — a region silently dropped by Yandex
  was reported as a clean success. Headlines/texts/budget deliberately stay
  on the pre-navigation read: they are the backstop for divergences caused
  by the click itself, which a reload would discard.
- The reload targets the **edit** page, not the overview page the click
  redirects to: a launched campaign's overview is the stats dashboard and
  renders no region widget at all. That the **edit** page does render it for
  a LAUNCHED (non-DRAFT) campaign is an assumption, not a live-verified
  fact — `_read_region_tags` was verified on the create page only (#653),
  and no existing command reads region from the edit page. Tracked in #776,
  gated on goal support; if wrong, `masters add --launch` with a region
  fails *after* the campaign is live (a false failure, not data loss).
  Region tags are compared as a subset
  (selecting a region can pull in implied parent/child nodes), and a click
  that never redirects now raises — naming the campaign that may already
  exist — instead of reporting success without an ID.
- The headline/text/budget read-back moved into its own
  `_read_created_form_mismatches`, called BETWEEN the terminal click and
  the redirect wait. Waiting for the redirect first would have read those
  fields off the page the campaign lands on — the stats dashboard, which
  renders no wizard slots and no budget input (only a DRAFT overview
  re-renders the form, #660) — and `_read_repeating_values` degrades an
  absent slot to `""` rather than raising, so every successful `--launch`
  would have been reported as "did not take effect as requested" on a
  campaign that was in fact created and live. Found in this issue's
  cycle-review; `FakePage` now models a navigation replacing the DOM
  (`locators_after_navigation`), which is what the earlier fake could not
  express — it kept serving the create form's fields after the redirect.

**Fixed — `masters get` returned the URL of a Yandex promo banner instead of the campaign's landing page (#763):**

- `_extract_landing_url` picked the first anchor whose `href` contained
  `utm_source=`. Live recon confirmed the overview page always also renders
  a Yandex promo banner ("Yandex Neuro Ads") whose own href is itself
  UTM-tagged (`ya.ru/project/yna/?utm_source=yandex&...`). Once the
  campaign's own `LandingUrl` carried no UTM tail of its own (e.g. right
  after `update --landing-url`, per #761), that banner became the *only*
  href-based match and was silently reported as the campaign's `LandingUrl`
  — this was not a caching issue, as the issue's title suggested, the
  selector was simply reading the wrong anchor. When the campaign's URL did
  carry a UTM tail, both anchors matched and the campaign's own link won
  only by DOM order, i.e. the old selector was correct by accident.
- Replaced with `_OVERVIEW_LANDING_LINK_SELECTOR`
  (`[data-testid="CampaignHeader"] a[data-testid="Link"]`), confirmed live
  to resolve to exactly the campaign's own link (1 match) regardless of
  whether its URL carries UTM params. `masters get`'s output format is
  unchanged — `LandingUrl` still carries the full href including any UTM
  tail.

**Changed — `SmartCampaign` bidding-strategy builder dedup (#592):**

- The `build_smart_campaign_search_strategy` / `build_smart_campaign_network_strategy`
  pair each carried a ~200-line copy of the same validation pipeline
  (ExplorationBudget / CustomPeriodBudget all-or-none checks, per-subtype
  field-support enforcement, WSDL `minOccurs=1` gating, `LimitPercent`
  range validation, `BudgetType` update-only gating). This is hoisted
  behind a single `_SmartStrategyConfig` NamedTuple + `_build_smart_strategy_block`
  core, mirroring the `_TextStrategyConfig` / `_DynamicTextStrategyConfig`
  precedent (#581, #591). `_assemble_strategy_block` (the shared
  CustomPeriodBudget/ExplorationBudget/BudgetType tail already extracted
  in #591) continues to own the final block assembly unchanged.
- The `CustomPeriodBudget` / `ExplorationBudget` blocks are now constructed
  via the shared `_build_custom_period_budget` / `_build_exploration_budget`
  helpers (`exploration_yes_only=False`, per the cached WSDL
  `general:YesNoEnum`) instead of a per-builder `*_values` dict + manual
  `len != len` presence check.
- Behavior is byte-for-byte identical: `--help`, `--dry-run` payload and
  every `UsageError` text are unchanged (verified by a before/after diff
  across default-flow, mutex, required-field, LimitPercent, budget-type
  and every-subtype-family scenarios on both Search and Network). This is
  the second of four planned per-campaign-type PRs under #592
  (dynamic_text done in #754); unified_campaign and mobile_app remain as
  follow-up.

**Fixed — `masters update --add-target-action`/`--remove-target-action` verification could trust an incomplete first read of the "Целевые действия" table (#750):**

- Round 3 of cycle-review on #749 found that `_verify_saved`'s add/remove
  verification, while hardened against every *exception*-raising failure
  mode (rounds 1-2), had no *positive* completeness signal for a read that
  raises nothing at all: the table can go through a genuine, non-throwing
  empty/partial interval while hydrating, and a removed goal's absence from
  that snapshot alone was indistinguishable from a real removal.
- Live recon against the test master 'Тест' (campaign 713277109) confirmed
  the race: the row-testid locator's own `.count()` (and even the
  `TargetActionsSection` element itself) can drop to 0 for over a second,
  starting a few seconds after `_wait_for_edit_form` returns, before the
  real row set (re)appears — no section-scoped loading/spinner
  `data-testid` exists to poll instead.
- New `_wait_for_target_actions_settled` (`direct_cli/browser/masters.py`)
  requires 5 consecutive equal row-count reads, 300ms apart, before
  `_verify_saved`'s add/remove retry loop trusts any read of the table —
  same shape as `_wait_for_audience_section`'s tag-count settling
  (issue #681).
- Codex adversarial review of this PR (#753) caught a follow-on gap: the
  settling wait's `bool` return value was being discarded, so a settle
  TIMEOUT fell straight through into the retry loop — which itself stops
  at its first matching read — reproducibly letting a still-hydrating,
  never-settling table report a false "removal confirmed". `_verify_saved`
  now treats a settle timeout as its own mismatch (same reporting path as
  every other verification failure) instead of silently proceeding.
- A second round of Codex adversarial review found the settling wait and
  the retry loop's own read are two genuinely separate DOM reads —
  settling certifying a stable row *count* does not certify that the
  retry loop's next, independent full-snapshot read lands on the same
  settled state (reproduced: a stable pre-dip streak followed by a single
  post-settle empty read was enough to report a no-op removal as
  successful). The add/remove match predicate now requires
  `_TARGET_ACTION_STABLE_STREAK` consecutive matching reads of the full
  requested state, not just one, before accepting it.

**Changed — `DynamicTextCampaign` bidding-strategy builder dedup (#592):**

- The `build_dynamic_text_search_strategy` /
  `build_dynamic_text_network_strategy` pair each carried a ~280-line
  copy of the same validation+assembly pipeline (ExplorationBudget /
  CustomPeriodBudget all-or-none checks, per-subtype field-support
  enforcement, WSDL `minOccurs=1` gating, `BudgetType` handling, final
  `Strategy*Add` block assembly). This is hoisted behind a single
  `_DynamicTextStrategyConfig` NamedTuple + `_build_dynamic_text_strategy_block`
  core, mirroring the already-proven `_TextStrategyConfig` pattern (#581).
- The old `_assemble_dynamic_text_strategy_block` (block-assembly only) is
  replaced by the new core. The `CustomPeriodBudget` / `ExplorationBudget`
  blocks are now constructed via the shared `_build_custom_period_budget` /
  `_build_exploration_budget` helpers (`exploration_yes_only=False`, per the
  cached WSDL `general:YesNoEnum`), instead of a per-builder `*_values` dict
  + manual dict literal.
- Behavior is byte-for-byte identical: `--help`, `--dry-run` payload and
  every `UsageError` text are unchanged (verified by a before/after diff over
  38 representative error+payload scenarios). The one intentional asymmetry
  is preserved as an explicit config flag: the Search side intentionally
  surfaces the wire-level `BudgetType` round-trip error instead of
  pre-checking presence (#362 adversarial-review feedback), while the
  Network side keeps its stricter up-front presence checks
  (`budget_type_presence_checks`).

**Added — `WeeklySpendLimit` support for HighestPosition/ManualCpm strategies (#610):**

- Live WSDL drift check (`scripts/check_wsdl_drift.py`, 2026-08-04) confirmed
  Yandex added a `WeeklySpendLimit`-only `StrategyHighestPosition`/
  `StrategyHighestPositionAdd` subtype to `UnifiedCampaignStrategyAddBase`
  and `MobileAppCampaignStrategyAddBase`, and a `WeeklySpendLimit`-only
  `StrategyManualCpm`/`StrategyManualCpmAdd` subtype to
  `CpmBannerCampaignNetworkStrategyAddBase`. `tests/wsdl_cache/campaigns.xml`
  refreshed accordingly (scoped to these fields only; the unrelated
  `WeeklyBudgetRollover` drift observed in the same check is out of scope
  for this issue).
- `campaigns add`/`update --type UNIFIED_CAMPAIGN --search-strategy
  HIGHEST_POSITION` / `--network-strategy` now accepts the existing
  `--unified-search-weekly-spend-limit` / `--unified-network-weekly-spend-limit`
  flags for `HIGHEST_POSITION` (previously rejected as a no-subtype legacy
  strategy).
- `campaigns add`/`update --type MOBILE_APP_CAMPAIGN --search-strategy
  HIGHEST_POSITION` now accepts the existing
  `--mobile-search-weekly-spend-limit` flag (Network side has no
  `HIGHEST_POSITION` enum value in the WSDL, so it stays Search-only).
- `campaigns add`/`update --type CPM_BANNER_CAMPAIGN --network-strategy
  MANUAL_CPM` now accepts a new `--strategy-weekly-spend-limit` flag; every
  other MANUAL_CPM detail flag remains rejected (`StrategyManualCpmAdd`
  declares only `WeeklySpendLimit`).

**Added — `adgroups suspend`/`adgroups resume` (#573):**

- The AdGroups API service has no `suspend`/`resume` method (WSDL declares
  only `add`/`get`/`update`/`delete`) and `AdGroupUpdateItem` has no
  impression-status field either, so there is no 1:1 WSDL way to pause a
  whole ad group. The new commands emulate it the way the web UI and Direct
  Commander do: resolve the group's ads via `ads.get` and
  suspend/resume them via `ads.suspend`/`ads.resume`, batched in chunks of
  1000. This is a deliberate, documented exception to strict WSDL parity —
  tracked in `INTENTIONAL_EXTRA_METHODS` (`direct_cli/wsdl_coverage.py`),
  not a mis-classified `DRY_RUN_PAYLOAD_EXCLUSIONS` entry.
- `resume` cannot distinguish ads it paused from ads a human suspended by
  hand earlier: it resumes every ad currently in the group. Documented in
  `--help` and the README, not solved with state-tracking.
- An empty group (or one whose ads no longer exist) prints an empty
  `SuspendResults`/`ResumeResults` with no request sent, instead of sending
  an empty `SelectionCriteria.Ids` the live API would reject.
- `--dry-run` never touches the network: since the real `ads.suspend`/
  `ads.resume` body depends on `ads.get`'s result, it prints the `ads.get`
  lookup request that would run first.
- Classified `WRITE_SANDBOX` in `smoke_matrix.py`, matching `ads.suspend`/
  `ads.resume` (both are safely exercisable via `direct --sandbox`), not
  `DANGEROUS`.

**Added — `masters update --add-target-action` / `--remove-target-action` (#717):**

- Live recon (2026-08-04, test campaign 713277109) of the "Целевые
  действия" table's own "Добавить" popup (`--target-action-price` (#707)
  only ever replaced an EXISTING row's price, adding/removing a row was
  explicitly out of scope there). Clicking
  `TargetActions.OTHER.MiniGrid.AddButton` opens
  `AddTargetAction.OTHER` — a list rendered BELOW the table (not a modal)
  of `[role="option"]` entries, one per goal in the campaign's linked
  Metrika counter that ISN'T already a row; Yandex filters already-added
  goals out of this list itself, so there is no "goal already added" error
  state to reproduce — a goal id absent from the list is either not the
  counter's or already present. Confirmed live a freshly clicked option
  renders with an EMPTY price input (not a page default as originally
  guessed) and saving with it still empty is rejected client-side.
  Removing a row via its `CloseButton` needs no confirmation and removes
  it from the DOM immediately.
- `masters update --add-target-action "<goal_id>=<price>"` (repeatable)
  adds a NEW goal row and sets its price in one step — the price is
  REQUIRED (unlike `--target-action-price`, which only ever fills a price
  that's already there), since Yandex has no default for a freshly added
  row and rejects saving one with an empty price. The goal must belong to
  the campaign's linked Metrika counter and not already be a row —
  identified purely by its numeric Metrika goal id, same "never by label"
  rule as `--target-action-price` (goal labels are not unique across an
  account, see #707's CHANGELOG entry).
- `masters update --remove-target-action "<goal_id>"` (repeatable) removes
  an EXISTING goal row. Both flags share `--target-action-price`'s
  `--promotion-goal max-conversions`-only gating (refused up front
  together with `--promotion-goal max-clicks`), and the CLI refuses
  passing the same goal id to more than one of
  `--target-action-price`/`--add-target-action`/`--remove-target-action`
  in the same call. Verified via `_verify_saved`'s existing
  reload-and-reread convention (#704/#716) — a save Yandex silently
  rejects client-side, or that a hydration race under-reads, is
  distinguished from a genuine mismatch by retrying the read before
  reporting a hard error.
- Part of #681/#648 (Этап C, target actions/CPA sub-item); follow-up to
  #707, whose CHANGELOG entry documented add/remove as explicitly out of
  scope.

**BREAKING CHANGES — dropped Python 3.9 support (#737):**

- `vcrpy` 8.1.1 references `aiohttp.streams.AsyncStreamReaderMixin`, removed in
  `aiohttp` 3.14.x, breaking VCR patcher construction for every
  `pytest.mark.vcr` test. The fix (`vcrpy>=8.3.0`) requires Python >=3.10, so
  `requires-python` is now `>=3.10`. The CI test matrix drops 3.9 and adds
  3.14.

**Fixed — `masters add --region-id` verified only by label text, not RegionId identity (#657):**

- `--region-id` resolved to Yandex's canonical `GeoRegionName` (#652) and
  handed that bare name to the browser's `_set_region`, which selects the
  tree/tag-group widget's checkbox by exact label-text match. GeoRegions
  names are not globally unique, so a text-only match could in principle
  click a same-named decoy checkbox belonging to a different RegionId than
  the one requested — `_resolve_region_ids`'s own ambiguity guard already
  refused known-ambiguous names up front, but gave no protection against a
  markup/DOM surprise landing on the wrong same-named node at click time.
- `_resolve_region_ids` now returns `(name, region_id)` pairs instead of
  bare names, threaded through `masters add`/`create_master` into
  `_set_region`. When a `region_id` is known, `_set_region` additionally
  reads the checked checkbox's own `id` attribute (confirmed live it is
  always `id="region-node-<RegionId>"`) and refuses — unchecking the wrong
  node first — if it doesn't encode the requested RegionId, rather than
  trusting the label-text match alone. Plain `--region` text (no known
  RegionId) is unaffected and keeps matching by exact label text only, as
  before.

**Added — `masters update --target-action-price` / `masters targetactions get` (#707):**

- Live recon (2026-08-04, campaign 713234191, `ksamatadirect` account,
  promotion goal `max-conversions`) confirmed the "Целевые действия" table
  is the `max-conversions` counterpart to `--goal-price`'s `max-clicks`-only
  field (#696): a single `<table>` (`TargetActions.OTHER.MiniGrid`) with one
  `<tr data-testid="TargetActions.OTHER.<goalId>">` per goal already added
  to the campaign, where `<goalId>` is Yandex Metrika's own numeric goal id
  (read from the campaign's linked Metrika counter) — confirmed goal LABELS
  are not unique across an account (e.g. "Регистрация"/"Регистрация JS"/
  "Регистрация JS ретаргет" are distinct goals), so a goal can only be
  addressed by this numeric id, never by name. There is no separate
  "select this goal" control — a goal's presence as a row is what makes it
  selected; filling its price is the only action.
- `masters update --target-action-price "<goal_id>=<price>"` (repeatable,
  like `--headline`/`--text` from #665) sets an EXISTING goal row's price.
  Only applies under `--promotion-goal max-conversions`; refused up front
  together with `--promotion-goal max-clicks`, mirroring `--goal-price`'s
  own guard in the opposite direction. The goal must already be a row in
  the table — adding a brand-new goal is not covered by this CLI yet.
  Verified via `_verify_saved`'s existing reload-and-reread convention
  (#704) — a save that Yandex silently rejects client-side is reported as
  a hard error, not a false success.
- `masters targetactions get <campaign_id>` (new group, mirrors
  `masters adimages get`) reads the table read-only — `GoalId`/`Name`/
  `Price` per row — for auditing which goal/price is configured across a
  batch of campaigns, without needing to also fetch/parse `masters get`.
  A new group rather than folded into `masters get`: this data lives only
  on the `/edit/` page (a separate `page.goto` from `masters get`'s
  overview-page read), same reasoning as why `adimages` is its own group.
- Part of #681/#648 (Этап C, target actions/CPA sub-item), split out as
  #707.

**Fixed — `dictionaries get-geo-regions` ignored `--locale`, always returned English names (#658):**

- `GeoRegionName`/`ParentGeoRegionNames` always came back in English regardless
  of `--locale ru`/`en`, unlike the Direct web UI (including the Мастер
  кампаний region widget), which shows Russian names by default.
- The v5 API adapter already supports an `Accept-Language` header
  (`language` client param, same mechanism `reports get --language` uses) —
  `dictionaries get-geo-regions` (`direct_cli/commands/dictionaries.py`) just
  never set it. It now builds its client with
  `language=resolve_locale(ctx)`, so the resolved `--locale` (CLI flag >
  `YANDEX_DIRECT_CLI_LOCALE` env var > `ru` default) reaches the API as
  `Accept-Language`.
- Live-verified against the production API: `--locale ru` now returns
  "Москва"/"Москва и область"/"Россия" for region IDs 213/1/225; `--locale en`
  still returns "Moscow"/"Moscow and Moscow Oblast"/"Russia"; the no-flag
  default now also returns Russian names, matching the CLI's documented `ru`
  default (previously always English regardless of default).
- `dictionaries get` (the generic multi-dictionary command) is unaffected —
  only `get-geo-regions` builds its own client with the resolved locale.

**Fixed — `masters get`'s stat-tile extraction used a tick-stabilization guess instead of a real render marker (#708):**

- `_extract_stat_tiles` (`direct_cli/browser/masters.py`) previously scanned
  every button on the overview page for a 2-line "value\nlabel" shape and
  waited for that found set to stay unchanged for several consecutive poll
  ticks before trusting it as final (issue #697's stopgap) — a heuristic
  that structurally could not distinguish "this campaign genuinely has
  fewer than 5 tiles" from "the tiles just haven't started rendering yet".
- Live recon (12 runs across 9 distinct ACTIVE campaigns in one account)
  found a real DOM marker: each tile carries a stable
  `data-testid="ChartSummary.<key>"` (`shows`/`clicks`/`conversions`/`cpa`/
  `cost`), and all five render atomically in a single React commit — the
  first poll tick that observes any `ChartSummary.*` node always already
  has all five. `_extract_stat_tiles` now waits for that marker directly
  (mirroring `_OVERVIEW_TITLE_SELECTOR`'s convention) and reads the fixed
  testid set, instead of guessing with a tick count. No behavior change for
  the CLI's `Stats` output shape.

**Fixed — `masters get`/`archive`/`suspend`/`resume` on `DRAFT` campaigns (#660):**

- A `DRAFT` Мастер кампаний's overview page (`WIZARD_OVERVIEW_URL` itself, no
  `/edit/`) renders the editable wizard form, not the stats-dashboard
  overview every other status renders — no `CampaignHeader.MenuTrigger`, no
  status text, no stat tiles. This previously made `masters get` degrade to
  `{"CampaignId": ..., "LandingUrl": ...}` (with unhelpful "Could not read
  campaign name"/"Could not determine status" warnings) and made `masters
  archive`/`suspend`/`resume` crash with `BrowserSessionError` on a missing
  selector.
- `fetch_master` (`direct_cli/browser/masters.py`) now detects a `DRAFT`
  overview page via `CampaignHeader.Status` reading "Черновик"
  (`_is_draft_overview_page`) and reads `Name`/`Status`/`WeeklyBudget` from
  the form's header and budget input instead of the dashboard extractors —
  no `LandingUrl`/`Stats` (the form has neither).
- `archive_master`/`suspend_master`/`resume_master` now refuse a `DRAFT`
  campaign with a clear `BrowserSessionError` explaining there is no
  archive/suspend/resume action available for a draft (launch it first via
  `masters update --launch`), instead of crashing on a missing selector.
  No delete action exists for a Мастер кампаний draft anywhere in the UI
  (checked live, both the overview page and the grid row's own menu).
- Live-verified against campaign 713231614 (the draft copy left over from
  #659's recon) — see `tests/fixtures/masters_wizard_draft_overview.html`.
- `_is_draft_overview_page` checks `.count() == 0` before calling
  `inner_text()` on the `CampaignHeader.Status` locator — a non-DRAFT
  overview page has no such node at all, and calling `inner_text()` directly
  would make Playwright auto-wait its full actionability timeout (default
  30s) on every `masters get`/`suspend`/`resume` call before falling through
  to the normal dashboard extractors (caught in review; the module's other
  presence checks, e.g. `_is_draft_edit_page`, already use `.count()` for
  exactly this reason).
- That same `.count() == 0` snapshot, taken immediately after
  `goto(..., wait_until="domcontentloaded")`, raced the SPA's own hydration
  — the same class of bug issue #685 already fixed for the create page's
  step 1 field. `_is_draft_overview_page` now polls (up to 15s) for EITHER
  `CampaignHeader.Status` (DRAFT) or the non-DRAFT dashboard's own status
  body text (`_read_status_text`'s markers) to actually render before
  classifying the page, instead of concluding "not DRAFT" from a page that
  simply hadn't finished rendering yet (caught in review).
- The status-node poll above still only checked node *presence*
  (`.count() > 0`), not its text — a framework can mount
  `CampaignHeader.Status` before filling in its content, which would read
  as "rendered" while the node is still empty and misclassify a real DRAFT
  campaign as non-DRAFT. `_is_draft_overview_page` now polls for the node's
  actual (trimmed) text, not just its presence (caught in review).

**Fixed — images-section "ghost" render pass caused false "no images" reads (#687):**

- `_wait_for_images_editor` (`direct_cli/browser/masters.py`) previously
  trusted "editor present, no `StubN`" as a settled state. Live diagnosis
  found a third, earlier render stage — before any `StubN` placeholder
  round begins, `ImageSuggestionsEditor` briefly mounts with zero `StubN`
  AND zero `ContentImage` elements (observed live: under 1s to ~14.5s) —
  indistinguishable from a genuine empty-set settle by DOM shape alone.
  Confirmed 100% reproducible across 3 consecutive live runs: the
  pre-fix guard returned within ~4s reading `[]` for a campaign with 5
  real images, the exact "no images" false negative #687 describes.
- Fixed by only trusting "no `StubN`" once a real `StubN` round has been
  observed and cleared, OR `ContentImage` elements are already present,
  OR the "nothing yet" reading holds continuously for
  `_IMAGES_GHOST_GRACE_S` (20s) — covering a genuinely empty image set.
  `_IMAGES_EDITOR_TIMEOUT_MS` bumped 30s → 60s to accommodate the
  worst observed combined ghost+real timeline (43.6s, 11 repeat runs).
- Confirmed live 2026-08-03: `masters adimages get` on two campaigns with
  5 images each now correctly reads all images (previously reproducibly
  empty).
- Re-verified live 2026-08-03 in combination with PR #689's `commit` +
  `_wait_for_edit_form` navigation changes (raised as a possible gap by
  issue #695): direct instrumentation and 8 subsequent `masters adimages
  get` runs across both campaigns all correctly read 5 images each
  (12.3s-28.1s elapsed); no occurrence of a stuck/never-hydrating section
  was observed.

**Fixed — grid navigation `domcontentloaded` timeout (#682):**

- `_capture_grid_campaigns_request` (`direct_cli/browser/masters.py`) — the
  single navigation point for the campaigns grid, used by `masters list`,
  `get`, `archive`, and `update` — navigated with
  `wait_until="domcontentloaded"`. Live diagnosis in #671 found the grid is
  a virtualized SPA whose `document.readyState` never advances past
  `"interactive"`, so `domcontentloaded` could wait out its full 30s
  timeout even though the grid's own `GridCampaigns` data request had
  already fired.
- Switched to `wait_until="commit"`, which only waits for the response
  headers and the start of the document body — safe here because the
  actual wait for grid data is `page.expect_response(...)`, not the
  `goto` call itself. `assert_not_captcha`/`assert_authenticated` still
  see valid HTML at `commit` time: both are server-rendered gate pages
  (not part of the grid SPA), so their marker text is present in the
  initial document body before any client-side JS runs.
- Confirmed live 2026-08-03: `direct masters list --status all` completes
  in ~15-25s across repeated runs (previously could exhaust the 30s
  `expect_response` timeout).

**Fixed — `direct playwright login`/`doctor` navigation could time out on
`wait_until="domcontentloaded"` (#686):**

- The three navigations in `direct_cli/browser/session.py`
  (`login_persistent_session`'s Passport tab and poll probe,
  `capture_storage_state`'s grid verification) occasionally timed out on
  `domcontentloaded` during Passport's own slow initial paint — the same
  long-poll-connections issue #634 already worked around for
  `networkidle`, one navigation-event tier down.
- All three now use `wait_until="commit"` (returns as soon as the
  navigation is committed, before the target SPA's own JS runs) followed by
  a new `_wait_for_marker` poll for a concrete DOM marker —
  `[data-testid="auth-logo"]` for Passport, `[data-testid="Sidebar"]` for
  the authenticated Direct/grid shell (confirmed live 2026-08-03). Only
  once the marker is present does the caller trust `page.content()` for its
  captcha/auth checks.
- `login_persistent_session`'s polling loop (re-navigates to the grid every
  tick while the user is still logging in by hand) accepts either marker,
  capped at the poll interval rather than the full marker timeout — an
  unfinished login redirects the grid URL right back to Passport, and
  waiting on the grid's marker alone would burn the full timeout every
  tick until the user finishes.
- The marker poll now fails closed: if neither marker ever appears (a
  blank/unrendered shell, matching none of the captcha/login-page markers
  either), `login_persistent_session`'s initial Passport navigation and
  `capture_storage_state`'s grid verification raise instead of trusting an
  unrendered page's `page.content()`, and the login-completion poll loop
  treats an unrendered tick as "not authenticated yet" rather than a
  successful, verified login (cycle-review on #692).

**Fixed — `wait_until="domcontentloaded"` timeout on `masters` wizard-edit
navigation (#684):**

- All four `WIZARD_EDIT_URL` navigation sites (`_verify_saved`,
  `update_master`, `_open_images_editor`, `_verify_saved_images`) switched
  from `page.goto(url, wait_until="domcontentloaded")` to
  `wait_until="commit"` — `domcontentloaded` was observed to time out under
  real network conditions on this SPA (Yandex holds long-poll connections
  that can make even that early a lifecycle event hang), while `commit`
  only waits on the response itself and never hangs on page-internal
  behaviour.
- `commit` guarantees nothing about the DOM, so every site now polls a new
  `_wait_for_edit_form` helper for the edit form's first headline slot
  (`CampaignTitles0.textarea` — guaranteed present on any rendered edit
  page, DRAFT or not, since headlines are not optional) before touching
  the page, mirroring `_wait_for_images_editor`'s existing "wait for real
  content, not just the navigation call" discipline.
- `fetch_master_images`'s existing `_wait_for_images_editor` call is
  unaffected — confirmed this fix composes cleanly with it (the form-ready
  wait happens first, then the images-specific stub wait, as before).
- Cycle-review follow-up: `_wait_for_edit_form`'s poll loop now re-checks
  `assert_not_captcha`/`assert_authenticated` on every tick, not just once
  right after `goto(..., wait_until="commit")`. A captcha gate or expired
  session that the SPA's own JS renders in *after* that initial commit
  response was previously invisible to the one-shot checks and only
  surfaced as a generic timeout — losing the specific `BrowserCaptchaError`/
  `BrowserAuthError` that `_verify_saved_images`'s post-save caller relies
  on to know not to retry a non-idempotent image mutation.

**Added — `direct masters adimages delete/set` (#648):**

- Completes the `masters adimages` subgroup, so a campaign's image set can
  be managed end-to-end rather than only read (`get`) or appended to
  (`add`):
  - `adimages delete <ID>` removes images addressed by `--position`
    (1-based, as shown by `adimages get`), `--content-id`, or `--all`.
    `--all` on an already-empty set is an idempotent no-op; naming a
    position or content ID that doesn't exist is always an error. `--all`
    cannot be combined with `--position`/`--content-id` — the combination
    is ambiguous and risks silent data loss, so it is a `UsageError`
    rather than a silent "ignore the narrower ones".
  - `adimages set <ID> --image-file PATH` replaces the WHOLE set inside
    one modal session (every current image removed, every given file
    uploaded), so a 5→5 replacement never transiently exceeds the cap.
    With no files it requires `--allow-empty`, guarding against an
    accidentally-empty shell glob wiping the set — the empty end state
    stays reachable, just deliberately (or via `delete --all`).
- **Leaving a campaign with zero images is a valid end state.** This is
  what `_verify_image_set_mismatches`'s absolute end-state check (added
  with `adimages get`) exists for: `delete --all` genuinely asserts the
  saved set is now empty rather than inferring it from a count delta.
- Both accept `--launch` (same draft-publishing semantics as `masters
  update`) and are classified DANGEROUS: they can remove every image in a
  campaign and are not idempotent.
- **Confirmed live 2026-08-03** on DRAFT campaign 713234191:
  `delete --position`, `delete --all`, `set` (full replacement) and
  `set --allow-empty` all round-tripped correctly across a fresh reload.
  This also settles the one previously-unverified risk — Yandex's Save
  control stays clickable when the modal's selection is reduced to zero.

**Added — `direct masters adimages add` (#648):**

- `adimages add <ID> --image-file PATH` (repeatable) appends local
  PNG/JPEG/GIF files to a campaign's image set, refusing if the current
  count plus the new files would exceed Yandex's cap of 5. Works from an
  empty set — the case `masters update --image` refuses outright. Accepts
  `--launch` (same draft-publishing semantics as `masters update`).
- `_apply_image_operations` is the new bulk primitive: open the image
  manager modal ONCE, apply every removal and every upload, click Save
  once. Removals are located by thumb URLs captured before any removal, so
  a later removal in the same batch is not thrown off by the panel
  re-indexing as earlier cards disappear; uploads poll an ABSOLUTE expected
  panel size rather than `_set_image`'s relative "grew back to the original
  size" check, which only happens to work for an exact 1-for-1 swap.
  Nothing commits before the single Save, so any earlier failure leaves the
  saved set untouched. `_set_image` (what `update --image` uses) is left
  untouched.
- `_save_and_verify_images` wraps the shared post-save tail: resolve the
  draft-aware button label, click it, verify against an absolute expected
  end state, and translate a mid-verification session expiry into a "do
  NOT retry" error (uploads are not idempotent, so `_with_session`'s
  auto-retry must not re-run them).
- Classified DANGEROUS in the smoke matrix and listed in
  `scripts/test_dangerous_commands.sh`: Мастер кампаний has no sandbox
  equivalent, real files are uploaded, and a retried `add` appends again.
- **Confirmed live 2026-08-03** on DRAFT campaign 713234191, including
  uploading into a genuinely empty set.

**Added — `direct masters adimages get` (#648):**

- New `direct masters adimages` subgroup, the browser-driven counterpart to
  the API-side `direct adimages` group (Мастер кампаний has no API surface
  at all). `adimages get <CAMPAIGN_ID>` reports the campaign's whole image
  set — `Position` (1-based), `ContentId`, and `ThumbUrl` per image, plus
  `Count` and `MaxCount`.
- **An empty image set is a successful result (`Count: 0`), not an error**,
  unlike `masters update --image` which refuses outright when a campaign
  has no images. Images are optional on a Мастер кампаний campaign, exactly
  like ad images on a text ad via the API — there is no "at least one"
  invariant of the kind headlines and texts have.
- Read-only: the thumbnail URL is not exposed on the edit page itself, so
  this opens the image manager modal to read it and then abandons the modal
  WITHOUT ever clicking Save — nothing commits to the campaign. A campaign
  with no images skips the modal entirely, there being nothing to read.
- `_verify_image_mismatches` now delegates to a new
  `_verify_image_set_mismatches`, which checks an ABSOLUTE expected end
  state (every removed ID gone, every kept ID present, total size as
  expected) rather than assuming "removed count == added count". A point
  replacement is that general check with the two counts pinned equal, so
  the existing behaviour is unchanged.
- `masters adimages get` is the CLI's first three-level command; it is
  classified SAFE in the smoke matrix.

**Fixed — `_wait_for_images_editor` returned during a loading-stub state,
under-reporting a campaign's real image count (#648):**

- The edit page's "Изображения" section renders in TWO stages — first
  `ImageSuggestionsEditor` itself appears with four
  `ImageSuggestionsEditor.CampaignContents.StubN` loading placeholders and
  NEITHER `ContentImage.*` nor `.Open` present yet, then roughly 3s later
  the stubs are replaced by the real content. `_wait_for_images_editor`
  previously returned as soon as the outer container existed — i.e.
  during the stub window — so `_read_image_content_ids` read `[]` for a
  campaign that demonstrably had 4 real images, and `masters update
  --image` then refused to replace anything with "campaign has no images".
- **Confirmed live 2026-08-03, campaigns 713234191 and 713234204** (both
  with 4 real images each): the images section read back as empty before
  this fix and as 4 images after it. The two campaigns and their symptom
  exactly mirror the four-DRAFT regression `_wait_for_images_editor` was
  originally written to guard against (2026-08-02) — the guard just
  didn't cover this second render stage.
- `_wait_for_images_editor` now also polls until no
  `ImageSuggestionsEditor.CampaignContents.StubN` element remains, so
  every caller observes only the settled state, never the transient one.
  The timeout error message now says "did not finish rendering... may
  still be showing loading placeholders" instead of "did not render", to
  describe the stub case accurately.

**Added — `direct masters update --image` (#670, Этап D):**

- New repeatable `--image "N=/path/to/file.png"` flag on `direct masters
  update <CAMPAIGN_ID>` replaces the image currently at position N of the
  campaign's image set with a local PNG/JPEG/GIF file, driven through the
  edit page's image manager modal (`ImageSuggestionsEditorModal`).
- **Known limitation — the image set is reordered.** Yandex has no "replace
  this slot" primitive for images at all, only "remove from the set" and
  "add to the set", so the point replacement is composed from the two.
  Confirmed live 2026-08-02 (campaign 713234191, Save never clicked, no
  campaign mutated): a newly uploaded image is always appended to the END
  of the set, never inserted at the freed position — replacing position 2
  of `[A, B, C, D]` yields `[A, C, D, NEW]`, not `[A, NEW, C, D]`. The
  flag therefore means "replace the image currently at position N" (which
  one to drop), not "put the new image at position N". This has no effect
  on ad delivery — Yandex rotates images by performance regardless of their
  order — but the CLI help, README and this entry say so rather than
  implying a true positional swap.
- **No fixed slot count, unlike headlines/texts.** The edit page renders
  exactly as many `ContentImage` elements as the campaign has images, keyed
  by a Yandex content ID rather than an index, so the real upper bound for
  N is read fresh from the page. `_IMAGES_MAX_COUNT = 5` (Yandex's hard cap
  on set size) bounds CLI parsing only — `--image "5=..."` on a campaign
  with four images is refused by the browser layer as out of range, not
  silently appended as a fifth.
- **An empty image set is a legitimate state** (there is no "at least one"
  invariant as there is for headlines/texts), and it gets its own explicit
  error rather than a generic out-of-range one — this command only replaces
  images that already exist, it does not add the first one.
- The edit page is an SPA: `goto(..., wait_until="domcontentloaded")`
  returns before the images section exists, and reading too early yields an
  empty list indistinguishable from "this campaign genuinely has no
  images". Live-confirmed to produce a false "no images" failure on four
  consecutive campaigns that demonstrably had four images each. Hence
  `_wait_for_images_editor`, which reports a timeout as a hard error
  instead of silently treating it as an empty set.
- Nonexistent paths and extensions Yandex won't accept are rejected as a
  `UsageError` before any browser session opens, with the accepted suffixes
  imported from the browser layer's own `_IMAGE_UPLOAD_SUFFIXES` (mirroring
  the page's `accept="image/png,image/jpeg,image/jpg,image/gif"`, confirmed
  live) so the two can't drift.
- Post-save verification is **set-membership**, not positional, matching
  the append-to-end behaviour above; identity is read from the content ID
  in the `data-testid`, not from the thumbnail's visual availability (a
  broken preview does not mean a missing image — observed live).
- Because both the removal and the upload happen inside the same open
  modal, any failure before `Save` leaves the campaign's saved image set
  untouched — every error message says so explicitly.
- Adding an image beyond the current set, deleting one without replacement,
  picking from the modal's `USER`/`WEB_SITE`/`AI_GENERATED`/`NEURO_STOCK`
  libraries, and video are all out of scope (video is a separate follow-up:
  it uses a different control and a different processing pipeline).
- Each image is replaced through its own open/remove/upload/Save modal
  cycle, so replacing N images costs N cycles. Batching them into a single
  modal session looks possible (`set_input_files` accepts a list) but is
  not live-verified, so it is deliberately left for a follow-up.

**Changed — shared scaffolding in `direct_cli/browser/masters.py` (#670):**

- New `_poll_until` replaces five hand-rolled `deadline` /
  `wait_for_timeout(250)` loops and the two sentinel flags (`removed`,
  `uploaded`) that only existed because those loops were inline. It also
  makes `PlaywrightError` suppression uniform — previously only one of the
  five loops suppressed it.
- New `_read_testid_suffixes` collapses `_read_image_content_ids` and
  `_read_modal_selected_thumb_urls`, which were the same prefix-scraping
  body twice.
- New `_validate_image_paths` lifts the extension/existence check out of
  the Click callback body.

**Added — `direct masters update --headline`/`--text` (#665, Этап B):**

- New `--headline "N=text"` / `--text "N=text"` flags on `direct masters
  update <CAMPAIGN_ID>` replace one existing headline/ad-text variant slot
  at a time (N is the 1-based slot shown on the edit page — 1-5 for
  headlines, 1-3 for ad text). Repeatable for multiple slots in one call.
- **Deliberate departure from this CLI's dominant list-field convention**:
  everywhere else, `update` replaces the WHOLE array in one call (e.g.
  `campaigns update --negative-keywords`, built on
  `_campaigns_base.py::_array_of_string_option`, which never reads the
  existing array before overwriting it). Мастер кампаний has no API at all
  — every mutation is a live page edit through a small, fixed set of slots
  — and forcing every variant to be re-typed to fix one typo would defeat
  the point of a partial update. A future refactor may want to unify this
  with the rest of the CLI's convention, but that isn't settled and is out
  of scope here. See `direct_cli/browser/masters.py::_set_repeating_value`
  for the full rationale.
- Writing to a slot that is currently empty is refused (`UsageError`) —
  this only replaces variants that already exist, it does not add new
  ones. Deleting a variant (clearing a slot) and editing variant weights
  are tracked as separate follow-ups, not implemented here.
- An out-of-range slot number (`--headline "6="`, `--text "4=x"`) is
  rejected at the CLI boundary too, with the bounds imported from the
  browser layer's own `_HEADLINES_SLOT_COUNT`/`_TEXTS_SLOT_COUNT` so the
  two can't drift. Previously only `_set_repeating_value` caught it, so a
  purely invalid argument launched a browser (and possibly an auth prompt)
  before failing as a `BrowserSessionError` instead of a `UsageError`.
- An empty or whitespace-only replacement (`--headline "1="`) is likewise
  refused, at the CLI boundary before any browser session opens and again
  in `_set_repeating_value` for non-CLI callers. Blanking a slot is a
  *delete*, not a replace, and it would have failed silently: the slot is
  cleared, `""` typed, the form saved, and the post-save check compares the
  re-read slot against the requested value — `"" == ""` matches, so the
  deletion of a live ad variant would have been reported as a successful
  update (found in review by both reviewers).
- The edit page's slots (`CampaignTitles{N}.textarea`/
  `CampaignTexts{N}.textarea`, 5/3 slots) turned out identical in shape and
  count to the create page's (#653), confirmed via a read-only recon
  against campaign 107707079 before writing any code — see
  `tests/fixtures/masters_wizard_edit_stage_b.html`.
- Reuses `_clear_text_field`/`_read_repeating_values` from the create-page
  implementation as-is; does NOT reuse `_add_repeating_values` (that
  function's contract — clear and rewrite every slot — is the opposite of
  a point replacement).
- Live-verified end to end against a real DRAFT campaign (713231614): a
  headline slot was replaced, confirmed saved via reload, then reverted to
  its original text the same way.

**Fixed — `direct masters update` on DRAFT campaigns (#668):**

- A DRAFT campaign's edit page has no "Сохранить кампанию" button at all —
  only `CampaignFormControls.saveDraft.button`/`.save.button` (the latter
  labelled "Запустить кампанию" here, which PUBLISHES the campaign — same
  testid suffix as the non-DRAFT save button, different label and
  consequence). `update_master` now detects DRAFT via the presence of
  `saveDraft.button` and clicks it by default (keeping DRAFT status); pass
  `--launch` to publish while saving instead. Previously `update` failed
  cleanly on any DRAFT campaign (issue #660's original gap) — this closes
  that gap for `update` specifically (`get`/`archive`/`suspend`/`resume`
  on DRAFT remain tracked separately in #660).
- Live-recon (2026-08-02, campaign 713231614) found the draft-save click
  redirects away from `/edit/` to the campaign's overview page, and NOT
  instantly (~5s observed) — `update_master`'s original immediate
  post-click reload raced this redirect and produced a false "did not save
  as requested" error even though the edit WAS actually saved server-side.
  Fixed by polling `page.url` until it leaves `/edit/` before re-navigating
  to verify, mirroring the pattern `copy_master` already uses for its own
  post-click redirect.

**Added — `direct masters update --name` (#663):**

- New `--name` flag on `direct masters update <CAMPAIGN_ID>` renames a Мастер
  кампаний, closing the gap `masters copy`'s docstring already pointed to
  (Yandex's own "— N" suffix on clones doesn't increment on repeated clones
  of the same source, so two copies can end up with the identical name).
- Edited via a separate header modal rather than a plain form input like the
  other three Этап A fields, but persisted only by the same terminal save
  action — see `direct_cli/browser/masters.py` module docstring.
- Can be combined with `--weekly-budget`/`--promotion-goal`/
  `--directs-helps` in the same call, sharing the page's single whole-form
  save.

**Added — `direct masters copy` (#659):**

- New `direct masters copy <CAMPAIGN_ID>` clones an existing Мастер кампаний
  via the overview page's "⋮" menu → "Клонировать" (`CampaignHeader.Menu.clone`,
  confirmed live), the same action a human uses in the web UI. Yandex
  pre-fills the new campaign end to end from the source (headlines, texts,
  images, video, display region, Metrika counters, target actions, weekly
  budget) — including the display region **verbatim**, which sidesteps the
  region text-matching issues `add --region`/`--region-id` can hit (issues
  #652/#656/#657) entirely, since nothing is retyped or re-matched.
- Live-verified end to end (campaign 107707079 → draft copy 713231614,
  confirmed both via the post-click URL redirect to the new campaign's
  overview page and via a `fetch_masters_list` grid diff before reporting
  success).
- `--draft`/`--launch` mirror `masters add`'s flag, but with the opposite,
  safer default: the copy is saved as a draft unless `--launch` is passed
  explicitly.
- Scope is intentionally narrow: `copy` is a 1:1 mirror of the web UI's
  clone action only — it does not rename, retarget, or edit any field on the
  copy beyond what Yandex itself does (it appends " — N" to the name). Use
  `masters update` afterwards for any further changes.
- **Not idempotent**, same as `add`: running it twice creates a SECOND copy,
  not an update to the first. No `--sandbox` — Мастер кампаний has no API at
  all, so there is no isolated test copy.
- Follow-up (not in this change): flags to override individual fields on the
  clone form, and a separate gap found during recon — `masters get`/
  `archive`/`suspend`/`resume` do not yet work against a freshly created
  `DRAFT`-status campaign (issue #660).
- If the saved browser session is invalidated in the narrow window between
  the clone's terminal-button click and its post-click grid verification,
  `copy_master` now surfaces a plain error naming the already-created
  campaign instead of letting `_with_session`'s auth-retry silently
  re-run the whole clone (which would create a second copy — or, with
  `--launch`, a second live campaign — with no trace of the first).

**Added — `direct masters add --region-id` (#652):**

- New `--region-id` option resolves a numeric `RegionId` to Yandex's
  canonical `GeoRegionName` via the `GeoRegions` dictionary
  (`dictionaries.getGeoRegions`), instead of requiring the user to guess the
  exact wording the "Регион показов" widget accepts. Repeat for multiple
  regions, same as `--region`. Combines with `--region` — resolved names are
  appended to any `--region` values given.
- At least one of `--region`/`--region-id` is now required (previously only
  `--region`, always required); an unknown `RegionId` raises a `UsageError`
  pointing at `direct dictionaries get-geo-regions`.
- Unlike the rest of `direct masters` (which needs no Yandex Direct API
  credentials — see module docstring), resolving `--region-id` does need
  valid API credentials, since it makes `dictionaries.getGeoRegions`
  call(s) before opening the browser session.
- `GeoRegionName` values are not globally unique in Yandex's dictionary
  (distinct `RegionId`s under different parents can share a name); since
  the browser-side region widget matches by exact name text with no
  `RegionId`/parent verification, a `--region-id` that resolves to an
  ambiguous name now raises a `UsageError` instead of silently risking a
  live launch against the wrong geography — use `--region` with the fully
  qualified text for such names.
- Not a breaking change: `--region`'s existing text-based behavior is
  unchanged.

**Fixed — `direct masters add`: URL field selector (#650):**

- Yandex replaced step 1's plain `<input placeholder="...">` with a Combobox
  whose text control is a `contenteditable` `<div role="textbox">` — the
  placeholder text itself is unchanged, but Playwright's
  `get_by_placeholder()` only matches `<input>`/`<textarea>` elements, so it
  silently stopped finding the field and every `masters add` call failed
  with "Could not find or fill the landing-page URL field".
- Live re-recon (2026-08-02) found the field now carries a stable
  `data-testid="CampaignFormUrl.Textinput"`, and the "Далее" button next to
  it carries `data-testid="CampaignFormUrl.button"` — both selected directly
  now instead of by placeholder text / accessible name. The field is filled
  via `.type()` (keystroke simulation) instead of `.fill()`, since `.fill()`
  does not work on a `contenteditable` element.
- Also confirmed live: unlike before, the "Далее" button only renders once
  the field has text — Playwright's own click-time actionability wait
  handles this without extra polling.

**Fixed — `direct masters add`: step 2 selectors (#653):**

- With #650's step-1 fix in place, `masters add` reached step 2 and failed
  there instead: headlines, texts and the region field had all migrated to
  new markup. Live re-recon (2026-08-02) confirmed each one.
- **Headlines/texts** are no longer a single "current variant" input plus an
  "add another" control. Yandex now pre-renders a FIXED set of
  `contenteditable` slots (5 headlines, 3 texts) addressed by stable
  `data-testid`s (`CampaignTitles{N}.textarea` / `CampaignTexts{N}.textarea`),
  mostly AI-pre-filled from the landing page. Each value is now typed into
  its own slot by index, and read back via `inner_text()` (a
  `contenteditable` `<div>` has no `value`). Passing more values than there
  are slots is now a clear error instead of a silent drop.
- **Every** slot is **cleared before typing** — not just the ones being
  filled. Two separate hazards: `.type()` appends from wherever the click
  left the caret, so an uncleared slot got the value spliced into the middle
  of Yandex's text (confirmed live as `Центр оздоровления и китайско<typed>й
  гимнастики цигун!`); and every non-empty slot is a *published ad variant*,
  so leaving the unused ones pre-filled meant a single `--headline` launched
  that headline plus four AI-written ones the caller never reviewed. Both
  violate this module's contract of never publishing unreviewed copy on a
  page with no sandbox and no rollback.
- A slot that cannot be cleared is now a **hard error** instead of a silent
  best-effort skip: the terminal "Запустить кампанию" click happens before
  any read-back, so a swallowed clear failure would have shipped mangled
  copy and only reported an uncertain result afterwards.
- `_verify_created` now also rejects **unrequested** headline/text variants,
  not just missing ones. The previous membership-only check ("is each
  requested value present?") passed while AI-generated leftovers sat in the
  remaining slots.
- The `browser` extra now requires **`playwright>=1.44`** (was `>=1.40`):
  clearing a slot uses the `ControlOrMeta` modifier, which older versions
  reject server-side with `Unknown modifier`.
- A click failure on an **unused** slot (no caller-supplied value for it) is
  now fatal too, not a soft skip — a click failure does not distinguish
  "not rendered" from "obstructed but still holding AI-generated copy".
- The headline/text state check now runs **before** the terminal
  "Запустить кампанию"/"Сохранить как черновик" click, not only after: a
  clear that reports success without exception (a prevented Backspace, a
  lost selection, a rerender) can leave a slot's stale text intact, and
  `.type()` would append onto it rather than replace it. `create_master`
  now refuses to click the terminal button at all if the headline/text
  slots don't already match what was requested, instead of publishing the
  mismatch and only reporting it afterward.
- **Region** moved from a text combobox with autocomplete to a tree/tag-group
  widget (`RegionsTreeTagGroup`), which needed a genuinely different
  selection flow, not a new selector for the old one: open the popup via its
  launcher, type into the separate filter field that only exists while the
  popup is open, then tick the checkbox whose label is an EXACT match —
  typing a region auto-expands its parents and children, so a "contains"
  match would select the wrong node. Selected regions are read back from the
  widget's tags rather than from an input's value.
- The region click targets the **label**, not the `<input>` it wraps: the
  input resolves and even reports `is_visible() == True`, but clicking it
  times out on Playwright's actionability check, since the real hit target is
  the styled label. The input is still used to read state back — a label
  click toggles, so the read-back confirms the region really ended up
  selected instead of silently unchecking an already-selected one.
- The open→filter→select sequence is retried, and each retry starts from a
  known state: the launcher toggles the popup (so it is only clicked when the
  popup is closed) and typing appends to a `contenteditable` (so the filter
  field is cleared before every retype). Without both, retries could only
  ever be no-ops.
- A step-2 timeout now reports whether the page is still on step 1 (Yandex
  still scanning the landing page) or already past it (markup change),
  instead of leaving `--headful` as the only way to tell.
- Re-verified live and left unchanged: weekly budget, "Директ помогает" and
  "Цель продвижения" still render under real headings, so their existing
  heading-proximity locators were not broken by this migration.

## 0.5.1

**Added — `direct masters archive` (#633):**

- New command that archives a Мастер кампаний. Live recon confirmed Yandex's
  UI has **no separate "delete" action** for it — neither the campaigns
  grid's row menu nor the overview page's own menu has a "Удалить" item,
  only "Архивировать" (issue #633 comment documents the DOM structure
  found live). This is the closest thing to delete Мастер кампаний has.
- Clicks the overview page's "⋮" menu then "Архивировать" — both selected
  via stable, confirmed-live `data-testid` attributes
  (`CampaignHeader.MenuTrigger`/`CampaignHeader.Menu.archive`), unlike
  `suspend`/`resume`'s best-effort text-matched candidate buttons.
- Verifies success by re-reading the campaigns grid (`fetch_masters_list`)
  and confirming the status actually became `ARCHIVED`, rather than
  trusting the click alone. Idempotent: an already-archived campaign is a
  no-op warning, not an error.
- **Irreversible from this CLI** — there is no `masters unarchive`.
  Classified `DANGEROUS` in `direct_cli/smoke_matrix.py` (same as
  `suspend`/`resume`): Мастер кампаний has no API and thus no `--sandbox`
  isolation, so any exercise of this command hits a real account.

**Added — `direct masters update` (#631, Этап A):**

- New command that edits a single Мастер кампаний's settings page
  (`/wizard/campaigns/{id}/edit/`). This first stage covers exactly three
  simple scalar fields: `--weekly-budget` (integer, Недельный бюджет),
  `--promotion-goal` (`max-conversions`/`max-clicks`, Цель продвижения), and
  `--directs-helps`/`--no-directs-helps` (Директ помогает — auto-apply
  Yandex recommendations). At least one flag is required.
- Live investigation (see `tests/fixtures/masters_wizard_edit_stage_a.html`)
  found the edit page is a single form with one "Сохранить кампанию" button
  — there is no per-section independent save. `update_master` therefore
  submits the whole form on every call; fields not passed as flags are left
  untouched (their current on-page value is preserved simply by never
  filling/toggling their input).
- New `direct_cli/browser/masters.py` functions: `update_master` plus
  private `_set_weekly_budget`/`_set_directs_helps`/`_set_promotion_goal`
  setters. Each field setter follows the module's existing "click, then
  verify the change actually took effect" convention (`_suspend_or_resume`)
  rather than trusting a click alone. `update_master` itself also verifies:
  after clicking save it re-navigates to the edit page and re-reads every
  requested field (`_verify_saved`), raising `BrowserSessionError` on any
  mismatch instead of reporting a false success — so a click that doesn't
  actually persist (rejected validation, session/redirect failure) is a
  hard error, not a silent success.
- `_click_save` and `_set_promotion_goal`'s option click use
  `get_by_role(..., exact=True)`, not a substring `get_by_text` match — an
  exact accessible-name match, scoped to the actual button/option role,
  avoids clicking an ancestor container whose text merely contains the
  target label.
- Later Этап (B/C/D) fields — headline/text variant lists, sitelinks,
  audience, Metrika counters/goals, budget adaptation, images/video — are
  tracked separately in issue #631 and not implemented here.
- No `--sandbox` equivalent exists for this browser-driven mutation (same
  rationale as `masters suspend`/`resume`, #630) — classified `DANGEROUS` in
  `direct_cli/smoke_matrix.py` and documented as manual-only in
  `scripts/test_dangerous_commands.sh`.

**Added — `direct masters add` (#632):**

- New command that creates a brand-new "Конверсии и трафик" Мастер кампаний
  by driving the same multi-field create wizard a human uses in the browser
  (`https://direct.yandex.ru/wizard/campaigns/new/`) — Мастер кампаний has no
  API surface at all, same as `list`/`get`/`suspend`/`resume`.
- Live recon (issue #632 step 0, see
  `tests/fixtures/masters_wizard_create.html`) found the create flow is NOT
  the multi-page "Далее" wizard the issue originally assumed: it is one
  micro-step (a landing-page URL field with client-side format validation)
  followed by a single long form, terminating in two buttons — "Запустить
  кампанию" (launch) and "Сохранить как черновик" (save as draft) — instead
  of `masters update`'s one "Сохранить кампанию".
- `--headline`/`--text`/`--region` are required (repeat the flag for
  multiple values) even though Yandex's own wizard can auto-generate
  headlines/texts by scanning the landing page — `add` refuses to silently
  publish AI-written ad copy the caller never reviewed, given there is no
  sandbox or rollback for Мастер кампаний mutations.
- `--weekly-budget` is optional. `--draft`/`--launch` (default `--launch`)
  selects which terminal button is clicked.
- **NOT idempotent**: running this twice with the same arguments creates a
  *second* campaign, not an update to the first — documented prominently in
  the command's own `--help` and in the README, per the issue's explicit
  "Риски" requirement.
- Classified `DANGEROUS` in `direct_cli/smoke_matrix.py` and documented as
  manual-only (verify with `--draft` first) in
  `scripts/test_dangerous_commands.sh` — no `--sandbox` equivalent exists for
  Мастер кампаний.
- After clicking the terminal button, re-reads the headline/text/budget
  fields to confirm the form actually reflects what was requested
  (`_verify_created`) rather than trusting the click alone — ported from
  `masters update`'s `_verify_saved` pattern (issue #631 review finding).
  Dropdown/option clicks (`_fill_landing_url`'s "Далее", `_set_region`'s
  suggestion, `_click_terminal_button`'s launch/draft button) use
  `get_by_role(..., exact=True)`, not a substring `get_by_text` match — same
  fix applied to `update_master`'s `_click_save`/`_set_promotion_goal`, to
  avoid clicking an ancestor container whose text merely contains the
  target label.
- Not end-to-end live-verified: step 0 recon was deliberately read-only (no
  campaign was created or saved during recon) — see the browser module's
  docstring for what remains to be confirmed against a real account before
  relying on this in production. In particular, `_verify_created` cannot
  re-navigate and reload the way `_verify_saved` does (the post-click
  destination URL is unconfirmed), so it only re-reads the current page
  immediately after the click — a strictly weaker check pending a live
  pass.

**Added — `direct masters login` (#635):**

- New interactive command that opens a visible browser window on a
  persistent Chromium profile owned by the CLI
  (`~/.direct-cli/chrome-profile/` by default, overridable with
  `--profile-dir`). Log in by hand once via Yandex Passport; the command
  polls until the session is confirmed authenticated (or times out after
  `--timeout` seconds, default 300) and exits.
- Independent of `direct playwright login`/the macOS Keychain entirely —
  this never touches the user's real Chrome profile, so it works
  identically on macOS/Linux/Windows at the cost of a one-time manual login
  instead of a transparent cookie copy.
- `direct masters` (`list`/`get`/`suspend`/`resume`) prefers this persistent
  profile automatically whenever it exists, ahead of the saved
  `playwright login` session — see the new tier 1.5 in
  `direct_cli/commands/masters.py`'s session-resolution docstring.
- Interactive by design (blocks waiting for a human); classified
  `DANGEROUS` in `direct_cli/smoke_matrix.py` and documented as
  manual-only in `scripts/test_dangerous_commands.sh` — it cannot run in
  any automated smoke tier.
- The profile directory is chmod'd `0700` (it holds a live Yandex session in
  plaintext-readable cookies).
- New `direct masters logout` deletes the profile — the only way to revoke
  the on-disk session short of a manual `rm -rf`. A no-op with a warning
  (not an error) if no profile exists. Also classified `DANGEROUS`
  (local credential-store mutation, same category as `auth login`/`auth
  use`).
- `masters login` refuses to run without a terminal. It waits for a human,
  so in CI or a script it now fails immediately with a clear message instead
  of blocking for the full `--timeout` on a browser window nobody can see.
- `masters login` polls for completion on a separate page instead of the
  one the user is typing into. Previously the loop navigated the visible
  Passport tab to the grid once a second, wiping a half-filled login form
  or a pending 2FA prompt out from under the user.
- `masters login` refuses a `--profile-dir` that already exists without the
  CLI's own marker. Previously the marker was planted into whatever directory
  was named — so `masters login --profile-dir ~` marked the home directory as
  CLI-owned, and `masters logout` on the same path then accepted that marker
  as authorization to `shutil.rmtree` it. A failed login armed it just the
  same, since the marker was written before Chromium even launched.
- `masters login --profile-dir X` is now honoured by the read commands. The
  chosen directory is recorded, and `list`/`get`/`suspend`/`resume` resolve
  the profile through that record. Previously tier 1.5 looked only at the
  default location and passed no directory through, so a custom login path
  reported "Login confirmed" and was then silently ignored by every read —
  falling back to the Keychain the flag exists to avoid. `masters logout`
  clears the record along with the profile.
- The recorded profile path is stored and read as absolute. A relative value
  would have been re-resolved against whatever directory a later command ran
  from, so `masters logout` acted on a different profile depending on where
  the user stood.
- `masters` commands route through the persistent profile only when it holds
  an actual browser session, not merely when the directory exists. An aborted
  `masters login` leaves an empty profile behind; treating that as usable cost
  a wasted browser launch on every later command and bypassed the user's
  working saved session.
- `masters logout` refuses to delete anything `masters login` did not
  create. Every profile now carries a `.direct-cli-profile` marker file,
  and `logout` rejects a target that lacks it, is a symlink, or is not a
  directory. Without this a mistyped or shell-expanded `--profile-dir`
  (`.`, `~`) went straight into `shutil.rmtree` and recursively deleted an
  arbitrary tree.

**Added — `direct masters suspend` / `direct masters resume` (#630):**

- First mutating `masters` commands — stop/resume a Мастер кампаний by
  clicking its overview page's action button, then re-reading the status to
  confirm the change actually took effect (the click alone is never treated
  as success). Both are idempotent: a campaign already in the target status
  is a no-op with a warning, not an error. Neither has a `--sandbox`
  equivalent — Мастер кампаний has no API surface at all, so there is no
  isolated test copy; every mutation hits the real account (classified
  `DANGEROUS` in `direct_cli/smoke_matrix.py`, manual-only per
  `scripts/test_dangerous_commands.sh`).
- **Not live-verified:** the resume button's text ("Возобновить кампанию")
  is confirmed against a live account; the suspend/stop button's exact text
  is not — `direct_cli/browser/masters.py` tries a short list of plausible
  Russian labels and raises a clear error (suggesting `--headful`) if none
  match, rather than clicking the wrong element.

**BREAKING CHANGES — `direct masters` no longer accepts `--login` (#639):**

- `direct masters list`/`get` dropped the `--login` option. Passing your own
  login there built a `?ulogin=<login>` URL, but `ulogin` is Yandex's
  *managed-client* (agency) parameter — passing your own login as the managed
  client produced "Доступ ограничен" and HTTP 401 on the grid's data calls,
  which is exactly why `masters list` found nothing. `direct masters` only
  ever reads the logged-in browser session's own account now; there is no
  agency/managed-client support and no replacement flag.

**Fixed — `direct masters list` found no Мастера кампаний at all (#639):**

- Three independent bugs, found via live diagnosis: (1) the `--login`/
  `ulogin` issue above; (2) the DOM selector
  (`a[href*='/wizard/campaigns/']`) never matched anything, because the
  campaigns grid is a virtualized SPA that renders zero such anchors; (3) the
  `status-filter` URL query parameter was silently ignored by the grid.
  `list` now replays the grid's own JSON data call
  (`POST /web-api/grid/api?operationName=GridCampaigns`) instead of scraping
  the DOM, paginates past its 200-row page limit, and filters status on the
  client side using `status.primaryStatus`.

**Added — `direct masters list --status`:**

- New `--status` option (`not-archived` default, plus `active`, `stopped`,
  `archived`, `all`) lets you see only archived Мастера кампаний, or every
  status at once — previously `list` had no status filtering at all.

**New — `direct playwright login` / `direct playwright doctor`:**

- `direct masters` previously re-decrypted Chrome's Yandex cookies via the
  macOS Keychain on every single call. `direct playwright login` decrypts
  once and persists the result as a Playwright `storage_state` session
  (`~/.direct-cli/playwright/session.json`, `0600`) — `direct masters`
  automatically prefers this saved session over a fresh Keychain round-trip,
  falling back transparently when no session is saved, `--profile-dir`/
  `--chrome-profile` was passed explicitly, or the saved session has expired.
  Purely additive: `direct masters` continues to work with zero setup.
- `direct playwright doctor` reports the health of the whole pipeline
  (playwright/cryptography installed, chromium downloaded, Chrome profile
  found, Keychain key derivable, cookies decryptable, saved session
  present/fresh) without ever logging in, launching a browser, or writing to
  disk.
- Neither command requires a Yandex Direct API token/login.

**Fixed — `direct masters` didn't work on macOS at all (#634):**

- `direct masters list`/`get` previously copied `Cookies` + `Local State`
  into a throwaway Chrome profile, assuming Chromium would decrypt the
  cookies itself. On macOS this silently failed: the cookie AES key lives
  only in the login Keychain (`Chrome Safe Storage`); `Local State`'s
  `os_crypt.encrypted_key` is populated only on Windows. Every cookie was
  discarded, producing an unauthenticated session that landed on Yandex's
  login page and then timed out (`networkidle` never settles there, since
  the login page holds long-poll connections).
- `direct masters` now reads the Keychain password itself, derives Chrome's
  AES-128-CBC key, decrypts only the Yandex Direct cookies it needs, and
  injects them into a fresh bundled-Chromium context via `add_cookies()` —
  no more temp-profile copying, and `channel="chrome"` (which required a
  real Google Chrome install) is no longer needed.
- Login-page and expired-session failures are now reported explicitly
  (`BrowserAuthError`) instead of surfacing as an opaque 30s timeout.
- New optional dependency in the `browser` extra: `cryptography>=41`.
- Linux is supported (Chrome's basic/no-keyring password store only);
  Windows is not yet.

**New — `direct masters` (#628):**

- Added `direct masters list` / `direct masters get <ids>` — read-only access
  to Мастер кампаний (Campaign Wizard), which has **no Yandex Direct API
  surface at all** (do not confuse with `UNIFIED_CAMPAIGN`, an unrelated v5
  API campaign type already supported by `campaigns add/get --type
  unified_campaign`). These commands drive a real Chrome session via
  Playwright, decrypting and reusing the user's own Chrome cookies for
  `yandex.ru` — no separate login flow (see the Fixed entry above for the
  macOS Keychain decryption path added in #634). Requires the optional
  `browser` extra: `pip install "direct-cli[browser]" && playwright install
  chromium`. `direct masters` degrades gracefully (per-section warnings, not
  a hard failure) when Yandex's page markup changes, since this data has no
  API contract to rely on. See `direct_cli/browser/` for the scraping layer.

**Internal — campaigns.py split, step 1 — CPM_BANNER (#613, part of #602):**

- Extracted the `CPM_BANNER_CAMPAIGN` `add`/`update` subtype-block composition
  (the former inline `elif campaign_type_norm == "CPM_BANNER_CAMPAIGN":`
  branches) into a new sibling module
  `direct_cli/commands/_campaigns_cpm_banner.py` (`build_add_block` /
  `build_update_block`). Both commands now snapshot their CLI parameters once
  (`p = dict(locals())`) and delegate. The CLI surface, every flag and every
  `--dry-run` payload is byte-for-byte identical (28 `test_campaigns_*cpm*`
  fixtures green).

**Internal — campaigns.py split, step 3 (#615):**

- Extracted the `SMART_CAMPAIGN` add/update subtype-block composition
  (≈285 lines) into a new sibling module
  `direct_cli/commands/_campaigns_smart.py`
  (`build_add_block` / `build_update_block`). The `add` and `update`
  commands now snapshot their CLI parameters once via `p = dict(locals())`
  and delegate; the SmartCampaign builder pulls only the smart-relevant
  flags from `p`. CLI surface, every flag and every `--dry-run` payload is
  byte-for-byte identical (16 `test_campaigns_*smart*` fixtures green,
  offline tier 2521 passed, WSDL parity + API coverage green).

**Internal — campaigns.py split, step 1 (#602):**

- Extracted all shared constants (`CAMPAIGNS_GET_CRITERIA_LIMITS`, `YES_NO`,
  `ATTRIBUTION_MODELS`, …), typed-flag validators (`_validate_max_length`,
  `_validate_sms_time`), payload builders (`_build_notification`,
  `_build_time_targeting`, `_build_relevant_keywords`,
  `_build_dynamic_placement_types`, `_build_frequency_cap`,
  `_build_package_bidding_strategy`, `_build_smart_package_bidding_strategy`,
  `_priority_goals_update_items`, `_route_cpa_flag`) and the reusable
  TextCampaign strategy `click.option` groups (`_TEXT_*_STRATEGY_OPTIONS` and
  their `*_UPDATE` variants) into a new sibling module
  `direct_cli/commands/_campaigns_base.py`. `campaigns.py` re-imports every
  name, so the CLI surface, every flag and every `--dry-run` payload is
  byte-for-byte identical. First step of an incremental decomposition; the
  per-campaign-type logic (`text`, `unified`, `dynamic`, `smart`,
  `mobile_app`, `cpm_banner`) follows in subsequent PRs.

**Internal — `make_get_command` covers the complex Group-4 `get`s (#588):**

- `adgroups get`, `keywords get`, `creatives get`, `strategies get` and
  `audiencetargets get` now register through the shared `make_get_command`
  factory (net −345 lines). They reuse the existing `extra_options` /
  `criteria_builder` / `criteria_limits` / `require_criteria_message` /
  `nested_field_options` hooks — the `--status`/`--statuses` mutual-exclusion
  guard (adgroups/keywords) lives in the per-module `criteria_builder`, not a
  new factory flag. adgroups (8) and strategies (16) exercise the factory's
  largest nested-`*FieldNames` sets to date.
- Factory ordering fix: nested `*FieldNames` are now parsed (and their
  provided-but-empty-CSV `UsageError` raised) *before* both the criteria-limit
  enforcement and the empty-criteria `require_criteria_message` guard, matching
  the order every hand-rolled command used. So a `--<nested> ""` combined with
  either no filter at all or an over-limit array reports the nested error, not
  the require/limit one (pinned by a new `test_dry_run` regression test). The
  parsed dict is still merged after the common params, so payload key order is
  unchanged, and this also restores the pre-factory nested-before-limits order
  for the already-migrated `bidmodifiers get`. No module lacking both a nested
  option and a `criteria_limits`/`require_criteria_message` is affected.
- No CLI surface change: `--help` (option order, all nested-field options, the
  `--is-archived` choice/default), `--dry-run` payloads, and the error-precedence
  edge cases (empty-nested vs. no-filter and vs. over-limit) are byte-identical,
  verified against 33 pre-migration baselines captured via CliRunner from the
  pre-migration tree. As with every prior `make_get_command` migration, the
  factory resolves the API client only on the live path, so these five `get`s
  now honor `--dry-run` as a token-free test seam (no behavior change vs. the
  other factory-backed commands).
- Two Group-4 `get`s stay hand-rolled as documented carve-outs (see `_get.py`):
  `ads get` (its `TextAdFieldNames` is always emitted with a per-field default,
  like the carved-out `keywordbids`) and `campaigns get` (its `--fields` rejects
  an explicitly empty CSV instead of falling back to the default `FieldNames`).

**Internal — `make_get_command` covers the criteria-limit `get`s `bids` / `bidmodifiers` (completes #587):**

- `bids get` (criteria-limit + require-at-least-one-filter, no `--ids`) and
  `bidmodifiers get` (criteria-limit + 13 optional nested `*FieldNames`
  projections + a defaulted `--levels` criteria) now register through the
  shared `make_get_command` factory, reusing its existing `criteria_limits`,
  `require_criteria_message` and `nested_field_options` hooks (no new factory
  parameters). Net −230 lines.
- No CLI surface change: `--help` (option order, the 13 nested-field options,
  the `--levels` choice/default), `--dry-run` payloads (the criteria-limit
  enforcement, the `bids get` require-filter `UsageError`, the always-present
  `Levels` criteria and nested-field params) are byte-identical (verified
  against pre-migration baselines).
- This closes the migratable surface of #587. The three remaining `get`s stay
  hand-rolled as documented carve-outs, each for a structural reason the shared
  factory deliberately does not encode: `leads get` (`--datetime-from` /
  `--datetime-to` sit between `--limit` and `--fetch-all` — a bespoke option
  order), `keywordbids get` (its nested `SearchFieldNames` / `NetworkFieldNames`
  carry their own per-field defaults and are always emitted, unlike the factory's
  provided-only nested projections), and `reports get` (a custom non-RPC TSV
  stream, not a JSON-RPC `get`).

**Internal — `make_get_command` covers the no-`--ids` / wire-quirk `get`s (part of #587):**

- `agencyclients get` (no `--ids`; filters by `--logins` / `--archived`) and
  `adextensions get` now register through the shared `make_get_command` factory.
  The factory gained two more optional parameters: `include_ids` (set `False`
  for resources with no id filter — the command supplies a custom
  `criteria_builder` from its own options) and `adextensions_wire_layout` (a
  single-command flag that reproduces adextensions' exact recorded wire layout:
  always emit `SelectionCriteria` even when empty, and order nested
  `*FieldNames` before `Page`). The empty `SelectionCriteria` is a recorded API
  contract — the `adextensions_get` read cassette replays it and the API accepts
  it, unlike adgroups/ads/keywords.
- No CLI surface change: `--help`, `--dry-run` payloads (incl. the empty-criteria
  and nested-before-`Page` cases) and the read cassettes are byte-identical
  (verified against pre-migration baselines). Remaining carve-out: `leads get`,
  whose `--datetime-from` / `--datetime-to` options sit between `--limit` and
  `--fetch-all` — a bespoke option order that doesn't fit the shared
  `get_options` stack, so it stays hand-rolled.

**Internal — `make_get_command` covers the nested-`*FieldNames` `get`s (part of #587):**

- `adimages get`, `retargeting get`, `sitelinks get`, `feeds get` and
  `clients get` now register through the shared `make_get_command` factory
  (net −175 lines). The factory gained three optional, generic parameters:
  `nested_field_options` (a tuple of `(flag, WSDL key, help)` for nested
  `*FieldNames` projections, parsed via the existing `parse_nested_field_names`
  and rendered between `--fields` and `--dry-run`), `ids_criteria_key` (the
  SelectionCriteria key for `--ids`; `clients` uses `ClientIds`), and
  `fields_help` (a resource-specific `--fields` wording, e.g. sitelinks'
  "Comma-separated SitelinksSet FieldNames"). The shared `get_options` decorator
  (`utils.py`) gained matching `nested_options` / `fields_help` hooks, both
  defaulting to current behavior so its other callers are unchanged.
- No CLI surface change: `--help` (option order, the nested-field option
  position, the custom `--fields` help), `--dry-run` payloads (including the
  `ClientIds` key and nested-field params), and the provided-but-empty
  `*FieldNames` `UsageError` are byte-identical (verified against
  pre-migration baselines). Deferred to a follow-up: `adextensions` (emits an
  empty `SelectionCriteria` + Page-before-nested key order), and `leads` /
  `agencyclients` (no `--ids`; bespoke required criteria).

**Internal — `make_get_command` covers the criteria-limit ad-target `get`s (part of #587):**

- `dynamicads get`, `smartadtargets get` and `dynamicfeedadtargets get` — three
  byte-for-byte identical command bodies — now register through the shared
  `make_get_command` factory (`direct_cli/commands/_get.py`) instead of hand-rolled
  copies (net −131 lines). The factory gained two optional, generic parameters:
  `criteria_limits` (forwarded to `enforce_criteria_array_limits`, command name
  derived as `"<group> get"`) and `require_criteria_message` (the "provide at
  least one filter" guard), plus a shared `ids_adgroup_campaign_states_criteria`
  builder for the `Ids`/`AdGroupIds`/`CampaignIds`/`States` selection shape.
- No CLI surface change: `--help`, `--dry-run` payloads, the over-limit and
  empty-criteria errors, and module patchability are byte-identical (verified
  against pre-migration baselines). Group 2 (nested `*FieldNames`) and the
  no-`--ids` commands (`bids`, `keywordbids`, `bidmodifiers`) follow in a
  separate PR.

**Features — human-readable `text` output for reference commands (#578):**

- Local reference commands now default to a human-readable `text` format instead
  of raw JSON: `trackingparams` (dynamic tracking-parameter reference) and
  `dictionaries list-names` (previously hardcoded JSON with no `--format`). Both
  expose `--format {text,json,table,csv,tsv}` / `--output` via the new shared
  `reference_output_options` decorator (sibling of `v4_output_options`, default
  `text`). API-data commands keep their `json` default.
- Global `output.py` fix: `--format table/csv/tsv` now render a list of scalar
  values (e.g. dictionary names) as a single `Value` column instead of a Python
  `repr` (`['Currencies', …]`) / empty output. Affects any caller that passes a
  scalar list, not just the reference commands.

**Features — preflight `SelectionCriteria` array caps on remaining read-get commands (#571):**

- `ads`, `adgroups`, `bids`, `bidmodifiers`, `campaigns`, `keywords`,
  `dynamicfeedadtargets`, `audiencetargets` `get` now reject over-long
  `SelectionCriteria` arrays before the request and surface the array name and
  ceiling instead of the opaque API `error_code=4001`. Extends the
  `enforce_criteria_array_limits` discipline added in #555 to the rest of the
  read-get surface. Per-filter caps were measured live against the Yandex Direct
  sandbox on 2026-06-17 (see `scripts/measure_criteria_limits.py` and the
  `*_GET_CRITERIA_LIMITS` constant in each command module for the exact
  transcript).
- Closes a downstream consistency gap: the MCP plugin
  (`axisrow/yandex-direct-mcp-plugin#201`) can now drop its own batch-size
  guard and forward the CLI error.

## 0.4.3

**Fixes — known limitation: clearing a carousel AdImageHash (#574):**

- `ads update --clear-image-hash` builds a valid scalar `AdImageHash: null`
  (visible in `--dry-run`), but the live v5 API can reject it with `Error 5005`
  (`adImageHash=<[<null>]>`). Root cause: the ad carries a **server-side
  carousel image structure** that the documented `Ads.update` API does not
  expose — `TextAd` has only a single `AdImageHash` (no `Carousel` field exists
  anywhere in the v5 WSDL). Such a carousel image cannot be cleared through the
  API; it can only be removed in the Direct web interface. The CLI now surfaces
  a readable hint on `5005`/`AdImageHash` (explaining the carousel cause and the
  workaround) instead of the opaque error. The request payload is unchanged —
  the scalar null the CLI sends is correct; the rejection is the server's.
  Workaround: replace the image with a single `--image-hash <other>`, which the
  API accepts even on an active ad.

**Features — batch `ads add` via `--from-file` / `--ads-json` (#562, #558 follow-up):**

- `ads add` now accepts a batch of flag-form ad rows from a JSONL file
  (`--from-file`) or an inline JSON array (`--ads-json`); each row is the same
  flag set keyed by the kebab flag name without the leading dashes (e.g.
  `{"type":"TEXT_AD","title":"...","text":"...","href":"...","adgroup-id":1}`).
  `--adgroup-id` becomes the batch default and may be overridden per row. Single
  typed-flag mode is unchanged.
- The ~400-line flag→object logic of `ads add` was extracted into a reusable,
  ctx-free `build_ad_object()` so the single-flag command and the batch
  normalizer emit byte-identical ad objects (golden-tested across every
  subtype).
- New shared `direct_cli/commands/_batch.py` engine (JSONL/inline loading,
  chunking, per-chunk send with partial-success reporting, dry-run preview,
  `add`/`update`-aware result key). `keywords add` was migrated onto it with no
  behavior change (its existing batch suite is the proof).
- Chunk size `ADS_ADD_MAX_BATCH = 100` (conservative chunk, not the 1000-object
  API ceiling — a partial failure rolls back at most 100 ads).

**Features — batch `ads update` via `--from-file` / `--ads-json` (#563, #558 follow-up):**

- `ads update` now accepts a batch of flag-form ad-update rows from a JSONL file
  (`--from-file`) or an inline JSON array (`--ads-json`); each row is the same
  flag set keyed by the kebab flag name without the leading dashes plus its own
  `id` and `type` (e.g. `{"id":5,"type":"TEXT_AD","title":"New"}`). The
  `--clear-image-hash` mechanic works per row as a JSON boolean. Single
  typed-flag mode is unchanged.
- The subtype-dispatch body of `ads update` (type validation, the
  incompatible-flag / "does not convert between subtypes" guard, per-subtype
  assembly, and the empty-subtype no-op guard) was extracted into a reusable,
  ctx-free `build_ad_update_object()` so the single-flag command and the batch
  normalizer emit byte-identical ad-update objects (golden-tested across every
  subtype). Reuses the shared `_batch.py` engine with `method="update"` /
  `result_key="UpdateResults"`.
- `--id` and `--type` become per-row in batch mode (each row carries its own);
  single-item mode still requires both. The per-row normalizer reproduces the
  command's `--id`/`--type` required checks, the `--image-hash` /
  `--clear-image-hash` mutex, and the same Click-type coercion as the single
  path (a JSON float `id` is rejected, not truncated).

**Features — batch `adgroups add` via `--from-file` / `--adgroups-json` (#564, #558 follow-up):**

- `adgroups add` now accepts a batch of flag-form ad-group rows from a JSONL
  file (`--from-file`) or an inline JSON array (`--adgroups-json`); each row is
  the same flag set keyed by the kebab flag name without the leading dashes
  (e.g. `{"name":"G","campaign-id":12,"region-ids":"225","type":"TEXT_AD_GROUP"}`).
  `--campaign-id` becomes the batch default and may be overridden per row.
  Single typed-flag mode is unchanged.
- The flag→object logic of `adgroups add` (type validation, the
  incompatible-flag guard, the negative-keyword compatibility check, region IDs,
  and per-subtype assembly) was extracted into a reusable, ctx-free
  `build_adgroup_object()` so the single-flag command and the batch normalizer
  emit byte-identical ad-group objects (golden-tested across every subtype).
  `--name` / `--campaign-id` / `--region-ids` become per-row in batch mode;
  single-item mode still requires them (parity-gate `INTERNAL_VALIDATION`
  entries). Per-row coercion runs every typed field through its single-flag
  Click type (a JSON float `campaign-id` is rejected, not truncated).
- The shared `_batch.send_batch` gained an optional `post` callable so
  `adgroups` keeps its endpoint routing: a `UnifiedAdGroup` payload must use API
  v501 (`_post_adgroups`). Because that routing keys off the whole body, a batch
  may **not** mix `UNIFIED_AD_GROUP` with other ad-group types — the CLI refuses
  the mix up front with a clear `UsageError` rather than send non-unified groups
  to the v501 endpoint.

**Features — batch `adgroups update` via `--from-file` / `--adgroups-json` (#565, #558 follow-up):**

- `adgroups update` now accepts a batch of flag-form ad-group-update rows from a
  JSONL file (`--from-file`) or an inline JSON array (`--adgroups-json`); each
  row is the same flag set keyed by the kebab flag name without the leading
  dashes plus its own `id` (e.g. `{"id":5,"name":"New"}`). The `--dynamic-feed`
  routing works per row as a JSON boolean. Single typed-flag mode is unchanged.
- The subtype-dispatch body of `adgroups update` (the mixed-subtype reject
  guard, per-subtype assembly, the `--dynamic-feed` DynamicTextAdGroup ↔
  DynamicTextFeedAdGroup routing, and the empty-payload no-op guard) was
  extracted into a reusable, ctx-free `build_adgroup_update_object()` so the
  single-flag command and the batch normalizer emit byte-identical objects
  (golden-tested across every subtype). `--id` becomes per-row in batch mode;
  single-item mode still requires it (parity-gate `INTERNAL_VALIDATION` entry).
  Per-row coercion runs every typed field through its single-flag Click type (a
  JSON float `id` is rejected, not truncated).
- Reuses the shared `_batch.send_batch` with `method="update"` /
  `result_key="UpdateResults"` and the `post=_post_adgroups` endpoint routing.
  As with `adgroups add`, a batch may **not** mix `UNIFIED_AD_GROUP` with other
  ad-group types (unified groups use API v501) — the CLI refuses the mix up
  front with a clear `UsageError`.

**Fixes — reject non-positive IDs before the request (#558):**

- Mutating commands and lifecycle ops took their object-ID selector
  (`--id` / `--adgroup-id` / `--campaign-id` / `--keyword-id` / `--client-id`)
  as a bare `int`, which accepted `0` and negatives and forwarded them to the
  API (opaque rejection). Every such selector now uses `click.IntRange(min=1)`
  and rejects a non-positive id with a clear `UsageError` (exit 2) before any
  request. Coverage is the full mutation surface, not a subset:
  - every `delete` / `suspend` / `resume` / `archive` / `unarchive` /
    `moderate` lifecycle command (via the shared `_lifecycle.py` factory);
  - `ads add` / `ads update`, `adgroups add` / `adgroups update`,
    `keywords add` / `keywords update`;
  - `campaigns update`, `feeds update`, `strategies update`,
    `retargeting update`, `negativekeywordsharedsets update`, `vcards add`;
  - `smartadtargets add` / `update` / `set-bids`,
    `audiencetargets add` / `set-bids`, `dynamicads add` / `set-bids`,
    `dynamicfeedadtargets add` / `set-bids`;
  - the bid setters `bids set` / `set-auto`, `keywordbids set` / `set-auto`
    (the `campaign-id` / `adgroup-id` / `keyword-id` "exactly one of" trios),
    `bidmodifiers add` / `set`;
  - `agencyclients update --client-id`.

  The ad-image lifecycle (`--hash`, a string) is unchanged. Secondary
  reference-ID flags that point at *other* objects inside a write payload
  (e.g. `--feed-id`, `--counter-id`, `--vcard-id`, `--region-id`,
  `--retargeting-list-id`) are left as-is for now and tracked as follow-up.
- Batch-size caps (the docs allow up to 1000 objects per add/update and 10000
  ids per delete) are intentionally **not** added: the CLI builds a
  single-item payload for every mutation, so there is no caller-controllable
  array to overflow. Multi-item batch mode (`--from-file`) for ads/adgroups is
  tracked as follow-up work.
- De-staled the `KEYWORDS_ADD_MAX_BATCH` comment: it claimed the API caps a
  `keywords.add` request at 10 (citing an outdated doc page that states no such
  number). The real documented per-call limit is 1000; the value `10` is a
  conservative chunk size for batch add, not the API ceiling — comment fixed,
  value unchanged.

**Fixes — explain Error 8300 on delete/moderate (#548):**

- `raise_for_api_result_errors` now appends a hint when the API returns code
  8300, mirroring the existing 8800 hint: the ad is likely not in `DRAFT`
  status, and `Status=UNKNOWN` is an API fallback value (a status outside the
  v5 enum), not a business status — such ads can only be archived/unarchived,
  not deleted or sent to moderation. Covers `ads delete` / `ads moderate` and
  any command routing through `format_output`. English-only, matching the 8800
  hint (`output.py` does not import i18n).

**Docs — audiencetargets get requires a filter (#554):**

- Clarified that `audiencetargets get` cannot page the whole account: unlike
  `retargeting get --fetch-all`, the live API hard-rejects an empty
  `SelectionCriteria` (error 8000 with no criteria, 4001 with `{}`). The
  required-filter guard now explains this and recommends the `campaigns get` →
  batched `campaign_ids` sweep instead. No API behavior change; message only.

**Fixes — preflight SelectionCriteria array limits on get (#555, P0):**

- `keywordbids get` now rejects `--campaign-ids` >10, `--adgroup-ids` >1000,
  `--keyword-ids` >10000; `dynamicads get` / `smartadtargets get` reject
  `--campaign-ids` >2 — before the request, with a clear `UsageError` (exit 2)
  naming the array and ceiling, instead of the opaque API `error_code=4001`.
  These are runtime ceilings (the WSDL declares the arrays `unbounded`), pinned
  next to each command with a doc/live-4001 citation, the same discipline as
  `KEYWORDS_ADD_MAX_BATCH`. Verified live 2026-06-16. Other `get` arrays
  (`AdGroupIds`/`Ids` on dynamic/smart, etc.) are intentionally **not** capped
  because the live API accepts them.

**Internal — dedup v4 Live output-option stack (#550):**

- Replaced the byte-identical `--format`/`--output`/`--dry-run` trio across the
  standard v4 Live and `balance` commands with a shared `v4_output_options`
  decorator (the v4 analogue of `get_options`, epic #491). The CLI surface is
  unchanged — same option order, names, `click.Choice(["json","table","csv",
  "tsv"])` format, defaults, and help. `v4account enable-shared-account` /
  `account-management` (reversed order, custom `--dry-run` help) and the
  dry-run-only `v4finance transfer-money` / `pay-campaigns` /
  `pay-campaigns-by-card` (no `--format`/`--output`) keep their divergent
  stacks and are intentionally excluded.

**Fixes — `ads update` can now clear AdImageHash (#552):**

- Added `--clear-image-hash` to `ads update`. The flag sends
  `AdImageHash: null` so an image can be removed from an existing ad — e.g.
  unblocking a `TEXT_AD` whose image was restricted in moderation — without
  recreating the ad. Supported for the three subtypes whose WSDL `AdImageHash`
  is nillable: `TEXT_AD`, `DYNAMIC_TEXT_AD`, `MOBILE_APP_AD`. It is **rejected**
  for `TEXT_IMAGE_AD` and `MOBILE_APP_IMAGE_AD`, which share the non-nillable
  `ImageAdUpdateBase.AdImageHash` — the live API returns error 8000
  (`AdImageHash cannot have the null value`) for those, verified directly.
  `--image-hash` and `--clear-image-hash` are mutually exclusive.
  Previously there was no way to reset the image: `--image-hash ""` was dropped
  by a truthy check, and `--image-hash null` sent the literal string `"null"`.

**Fixes — docs-URL drift regression (re-fixes #463):**

- Restored the four WSDL `docs` URLs for `dynamicads`,
  `dynamicfeedadtargets`, `smartadtargets` and `vcards` that the
  `tapi-yandex-direct` 2026.5.29 vendor update silently reverted back to the
  removed `…/dev/direct/doc/ru/<service>` HTML pages (which 404 since Yandex
  dropped those pages in September 2025). The fix from #464 was overwritten by
  the `rm -rf` + `cp -R` vendor sync; preflight
  (`scripts/check_all_docs_urls.py`) caught it. URLs now point back at the live
  `https://api.direct.yandex.com/v5/<service>?wsdl` endpoints — the only
  authoritative source still served.
- Fixed the same URLs at the source in the `axisrow/tapi-yandex-direct` fork so
  the next vendor update no longer re-introduces the dead pages.
- Added an offline regression guard
  (`tests/test_audit_wire_shape.py::test_removed_doc_services_pin_wsdl_url`):
  the four doc-removed services must keep WSDL `docs` URLs, failing in CI before
  the network preflight ever runs.

**Bug Fixes — reject empty-string CSV-ID flags in `adgroups` (#570):**

- `adgroups add` and `adgroups update` now reject an explicitly-provided
  empty/whitespace value for `--region-ids`, `--negative-keyword-shared-set-ids`
  and `--feed-category-ids` (e.g. `--region-ids ""`, `--region-ids " "`,
  `--region-ids ","`, or a batch row `{"region-ids":""}`) with a clear
  `UsageError` instead of silently dropping the field. Previously `parse_ids("")`
  returned `None` and the `if region_ids:` guards treated a provided-but-empty
  value identically to an omitted option; for `RegionIds` (WSDL `minOccurs=1` on
  add) that stripped a required field and sent an invalid body to the live API.
- The fix is centralized in a new `_require_nonempty_ids_option` helper that
  distinguishes `None` (option omitted) from an all-blank value, so single mode
  and `--from-file` / `--adgroups-json` batch mode behave identically for both
  add and update. A genuinely malformed value with real tokens
  (e.g. `225,,226`) still reports the precise `Invalid ID` error, unchanged.

## 0.4.2

**BREAKING CHANGES - get requires SelectionCriteria (#498):**

- `adgroups` / `ads` / `keywords` / `strategies` / `creatives` / `dynamicads` /
  `smartadtargets` / `audiencetargets` `get` now refuse an empty
  `SelectionCriteria` before the API call, raising a `UsageError` that asks for
  at least one filter — instead of sending `{"SelectionCriteria": {}}` (which the
  API rejects with the opaque error 4001 for ad-group/ad/keyword resources).
  Extends the same guard already shipped for `bids` / `keywordbids` in 0.4.1
  (#483). WSDL declares `GetRequest.SelectionCriteria` as `minOccurs=1` for all
  eight resources.
- `retargeting get` gains `--dry-run` and the shared read/pagination option
  stack; its `SelectionCriteria` stays optional (WSDL `minOccurs=0`), so a
  no-filter call is still valid and now omits the empty criteria from the
  payload.
- All eight commands and `retargeting get` build their request via the shared
  `build_common_params` helper, completing the dedup epic #491 (B3c).

**BREAKING CHANGES - auth precedence (#489):**

- Base `YANDEX_DIRECT_TOKEN` / `YANDEX_DIRECT_LOGIN` credentials from the
  environment or current-directory `.env` now win over the active OAuth profile
  selected by `direct auth use` when `--profile` is not passed. Explicit
  `--token`, `--login`, and `--profile` still take priority.
- `direct auth status` reports the selected effective credentials, including
  base env/`.env` and secret-manager fallbacks, instead of reporting only the
  active OAuth profile.
- `direct auth login` can now ask interactive users whether to save the OAuth
  access token and resolved login into the current-directory `.env`; the default
  answer is no.

**Docs — live-write coverage limitation (#538):**

- Documented why the SMART_CAMPAIGN / DYNAMIC_TEXT_CAMPAIGN / `adimages`
  live-write lifecycle (`dynamicads`, `smartadtargets`, `adimages`) stays
  recorded only as 3500/5004 error cassettes. Verified via direct API calls that
  the available sandbox **agency** account has no client accounts under it
  (`agencyclients.get` → empty), cannot create one (3001 "No rights to create
  clients", access by request only), and that without a client login every
  agency-scoped mutation returns 8000. Closed #538 as a documented account-tier
  limitation; no CLI code change. See `tests/MANUAL_COVERAGE.md`.

## 0.4.1

Russian-default CLI localization across all command modules (epic #466).

**Fixed — bug hunt (#483):**

- `bids get` / `keywordbids get`: refuse an empty `SelectionCriteria` before the
  API call, raising a `UsageError` that asks for at least one filter
  (`--campaign-ids` / `--adgroup-ids` / `--keyword-ids` / `--serving-statuses`)
  instead of letting the API reject it with the opaque error 4001.
- `bids set-auto`: require exactly one of `--campaign-id`, `--adgroup-id`, or
  `--keyword-id` via the shared `add_single_id_selector` (the three are mutually
  exclusive per the API docs), matching `bids set`.
- `reports get`: reject a `--fields` value that parses to an empty list (for
  example `",,,"`) before building the request, instead of sending an invalid
  `FieldNames: []` (API error 8000).
- Error-handling consistency: `get`/lifecycle handlers across `bids`,
  `keywordbids`, `negativekeywordsharedsets`, `balance`, `strategies`,
  `retargeting`, `ads` (all 8 commands), and `advideos` now re-raise
  `click.UsageError` / `click.ClickException` before the generic
  `except Exception`, so validation errors keep their Click formatting and
  exit code 2 instead of being downgraded to an `Abort`.
- Vendor `tapi_yandex_direct`: `to_columns()` no longer raises `IndexError` on
  report rows shorter than the header (pads with `""`); the error handler reads
  `error_detail` with `.get()` so an unfamiliar error structure no longer masks
  the original API error with a `KeyError`.
- `utils.parse_priority_goals_spec`: corrected the item type annotation to
  `List[Dict[str, Any]]` (items hold `"YES"/"NO"` strings, not only ints).

**Fixed — `--help` hung on a client-login network call (#480 follow-up):**

- After #480, `get_credentials` resolved the bare Client-Login via a network
  `clients.get` on every CLI invocation — including `<group> --help` — whenever
  an OAuth profile with an email login had not yet been migrated. That call had
  no timeout, so a slow link or a Yandex SmartCaptcha gateway could hang the
  CLI. Help/version passes now skip the resolver, the resolver is capped with a
  hard timeout, and the unit suite neutralizes it so tests never touch the
  network.

**Fixed — auth login saved Passport email, breaking v4 (#480):**

- `direct auth login` (OAuth / PKCE) stored the Passport email
  (`<login>@yandex.ru`) in `auth.json`, which Direct v4 AccountManagement
  rejects with `FaultCode 259` ("This client does not exist") — breaking
  `direct balance` and `direct v4account ...`. Login now resolves the bare
  **Client-Login** via a one-shot v5 `clients.get` (`resolve_account_login`),
  falling back to the Passport login only if that call fails.
- `get_credentials` migrates older profiles in place: when a stored OAuth login
  is an email whose local part matches the token owner's resolved Client-Login,
  it is rewritten to the bare login (one-time, persisted). Agency profiles whose
  login differs from the token owner are never clobbered, and an explicit
  `--login` is never overridden.

**Localized — interpolated error messages (#478), completing epic #466:**

- Rewrote all 121 interpolated `click.UsageError` / `click.BadParameter` /
  `print_*` messages (114 f-strings + 7 string concatenations) across the
  command modules into the stable `t("<template>").format(**kwargs)` pattern,
  with 96 unique English templates translated to Russian (6 shared templates,
  e.g. `Provide a non-empty comma-separated {wsdl_key} list.`, in
  `common.json`). Placeholder names, conversions, and format specs are
  preserved verbatim in both locales, so the rendered English text is
  byte-identical to before and the Russian render fills the same fields.
- `t()` gained `@overload` signatures (`str -> str`, `None -> None`) so
  `t(...).format(...)` type-checks without touching call sites.
- `tests/test_i18n.py` now (a) flags f-string / concat — not just static —
  bare literals in `_RUNTIME_MESSAGE_FUNCS` calls (also covering
  `print_success`), accepting only `t(...)` / `t(...).format(...)`; and
  (b) asserts placeholder parity between every English template key and its
  Russian translation. This completes the error-message localization checklist
  of epic #466.

**Localized — static error messages (#477):**

- Wrapped all 179 static `click.UsageError` / `click.BadParameter` string
  literals (and the `auth` OAuth-code `click.prompt`) across 33 command
  modules in `t(...)`, with Russian translations added to the per-module
  `translations/*.json` catalogs; seven messages shared across modules
  (e.g. `Provide at least one field to update`,
  `--status and --statuses are mutually exclusive`) live in `common.json`.
  Validation errors now render in Russian by default and in English under
  `--locale en`. Flag names, enum values, and WSDL field names are unchanged.
- Extended `tests/test_i18n.py::test_localized_groups_wrap_runtime_messages`
  to also scan `UsageError` / `BadParameter` / `prompt` / `confirm` (bare or
  `click.<Name>`); a bare string literal first argument is rejected. Only
  static `ast.Constant` literals are enforced for now — interpolated
  (f-string / concat) messages are stage B (#478).
- Test suite defaults the CLI locale to English (`tests/conftest.py` autouse
  fixture) so the existing English error-contract assertions stay valid; the
  Russian default remains covered by `tests/test_i18n.py`.

**Added — scalable i18n mechanism (#467):**

- Source-string-keyed translation catalog: the English `help=` / docstring /
  epilog text is the catalog key, with Russian translations in external
  `direct_cli/translations/*.json` files (one per module, plus shared
  `common.json`). No `cls=`/`help_key` edits in command modules —
  `cli._apply_directcli_classes` retypes every plain `click.Option` to
  `LocalizedOption` and localizes command/group docstrings and epilogs at
  render time.
- `t()` is now source-keyed and context-free safe (`set_active_locale`), so
  `print_*` runtime messages localize too. `--locale` is eager so the root
  `--help` epilog honors an inline `--locale`.
- `tests/test_i18n.py` gains a `LOCALIZED_GROUPS` registry with two enforced
  invariants per localized module: translation completeness (no silent English
  leak under the Russian default) and `print_*` runtime-message wrapping.
- `v4finance` migrated to the new mechanism and fully localized as the
  reference module.

**Localized — Core search (#468):**

- Russian help/docstrings for `campaigns`, `ads`, `adgroups`, `keywords`,
  `keywordbids`, and `bids` (510 unique strings across the six modules).
  WSDL field paths, enum values, and flag names are kept verbatim; only
  human-readable text is translated. These groups join `LOCALIZED_GROUPS`,
  so their translation completeness is now enforced by `test_i18n.py`.

**Localized — Targeting & creatives (#469):**

- Russian help/docstrings for `strategies`, `bidmodifiers`, `smartadtargets`,
  `vcards`, `feeds`, `dynamicads`, `audiencetargets`, `dynamicfeedadtargets`,
  `retargeting`, `negativekeywordsharedsets`, `adextensions`, `adimages`,
  `sitelinks`, `creatives`, `advideos`, and `turbopages` (247 unique strings
  across the sixteen modules). WSDL field paths, enum values, and flag names
  are kept verbatim; only human-readable text is translated. These groups
  join `LOCALIZED_GROUPS`, so their translation completeness is now enforced
  by `test_i18n.py`.

**Localized — Account, clients, reporting (#470):**

- Russian help/docstrings for `clients`, `agencyclients`, `reports`, `changes`,
  `auth`, `leads`, `dictionaries`, `keywordsresearch`, `businesses`, and
  `balance` (142 source strings across the ten modules). WSDL field paths,
  enum values, and flag names are kept verbatim; only human-readable text is
  translated.
- First modules with localized **runtime messages**: `print_*` calls carrying a
  human-readable literal (`auth` interactive prompts, the `agencyclients delete`
  not-supported notice) are now wrapped in `t()` so they follow the active
  locale. `print_error(str(e))` API-error passthroughs are unchanged. These
  groups join `LOCALIZED_GROUPS`, enforcing both translation completeness and
  the runtime-message wrapping invariant.

**Localized — v4 Live services (#471), completing epic #466:**

- Russian help/docstrings for `v4account`, `v4tags`, `v4forecast`,
  `v4wordstat`, `v4events`, `v4adimage`, `v4goals`, `v4keywords`, and `v4meta`
  (87 source strings across the nine modules). `v4finance` was already
  localized as the reference module in #467.
- With these groups, **all 42 CLI command groups are in `LOCALIZED_GROUPS`**:
  the completeness invariant now covers the entire command tree, so every
  English help/docstring string ships with a Russian translation under the
  Russian default. The `v4 Live` epilog (single-sourced docs URL) stays
  verbatim per the URL-registry rule. This closes the localization epic #466.

## 0.4.0

Milestone release closing the 0.4.0 roadmap (#123): typed Yandex Direct
API **v4 Live** CLI support and completion of the post-0.3.0 write-command
coverage gates. All public v4 input stays typed and canonical — no `--json`
passthrough — and mirrors `dg-v4/live/*` wire shapes 1:1.

**Added — typed v4 Live CLI:**

- v4 Live command foundation with typed Click groups and a `--dry-run`
  seam that prints the `{method, param}` body before token/locale
  enrichment (#124, closes #111 — typed CLI, not raw JSON passthrough).
- `v4finance` and `v4account` typed finance and shared-account commands
  (#125).
- `v4goals`, `v4events`, `v4wordstat`, and `v4forecast` typed commands
  (#126).
- `v4events get-events-log` and `v4forecast create-new-forecast` now expose
  every documented input field (#456).
- Russian-default CLI help with English opt-in, starting with `v4finance`
  (#458).

**Changed — write-command coverage gates:**

- Extended the WSDL schema gate to mutating operations; `keywordbids.set`
  is now enum-validated against its WSDL `*FieldEnum` (#118).
- Per-method `WRITE_SANDBOX` integration coverage completed — zero
  unexplained `NOT_COVERED` commands in `direct_cli/smoke_matrix.py`
  (#122).
- Closed the remaining mutating `DRY_RUN_PAYLOAD_EXCLUSIONS`; every
  declared WSDL operation now has a `PAYLOAD_CASES` fixture or a
  documented technical exclusion (#127).

**Tests / tooling:**

- Offline VCR cassettes for all v5 read-only commands (#455).
- v4 Live read cassettes and a fix for an unbounded retry-loop (#457,
  closes #454).
- Docs/wire-shape scanner with the 2026-05-29 sweep (#451).

`strict_parity_ok`, `live_model_parity_ok`, and `schema_parity_ok` all
report `true` in `scripts/build_api_coverage_report.py`.

## 0.3.16

**BREAKING CHANGES (regression fix — reverts 0.3.15 wire-shape changes):**

- `direct v4finance transfer-money` now requires `--currency` again and
  re-emits `Currency` on every `FromCampaigns` / `ToCampaigns` item.
  The 0.3.15 removal verified against `dg-v4/reference/TransferMoney`
  (legacy v4); the actual Live 4 docs at
  `dg-v4/live/TransferMoney` define `PayCampElement` with
  `CampaignID`, `Sum`, and `Currency`, and explicitly mark `Currency` as
  obligatory in the Live 4 changelog. The CLI now matches the live
  docs 1:1. See audit comment on #125 for the reproducible diff.
- `direct v4finance pay-campaigns` now requires `--currency` again and
  re-emits `Currency` on every `Payments[]` item. Same root cause:
  `dg-v4/reference/PayCampaigns` (legacy) lacks `Currency`,
  `dg-v4/live/PayCampaigns` (Live 4) requires it.
- `direct v4finance pay-campaigns` accepts `--pay-method Overdraft`
  again. The Live 4 changelog explicitly adds `Overdraft` for direct
  advertisers (paired with `Bank` for agencies). Only `Bank` keeps the
  `--contract-id` requirement.
- `direct v4finance create-invoice` now requires `--currency` again and
  re-emits `Currency` on every `Payments[]` item, mirroring
  `dg-v4/live/CreateInvoice`.

This release reverts the wire-shape changes shipped by PRs #441, #442,
#443 (which closed #432, #433, #434). The CLI lives in the `v4finance`
Live group and must mirror `dg-v4/live/*`, not `dg-v4/reference/*`.

## 0.3.15

**BREAKING CHANGES:**

- `direct v4finance transfer-money` no longer accepts `--currency`, and
  the wire-body no longer carries `Currency` on `FromCampaigns`/
  `ToCampaigns` items. The official v4 docs
  (`dg-v4/reference/TransferMoney`) define `PayCampElement` with only
  `CampaignID` and `Sum`; `Sum` is in conventional units. The CLI now
  matches the docs 1:1. Closes #432.
- `direct v4finance pay-campaigns` no longer accepts `--currency`. The
  v4 documentation (`dg-v4/reference/PayCampaigns`) defines
  `PayCampElement` with only `CampaignID` and `Sum` — `Currency` is not
  part of the wire-body and was never forwarded to the API. The option
  is removed entirely to make the CLI surface 1:1 with the docs.
- `direct v4finance pay-campaigns` no longer accepts `--pay-method
  Overdraft`. The v4 documentation
  (`dg-v4/reference/PayCampaigns#PayMethod`) lists only `"Bank"` as a
  supported value; `Overdraft` was a historical undocumented value
  retained by the CLI for sandbox flow. Strict 1:1 docs alignment
  drops it.
- `direct v4finance create-invoice` no longer accepts `--currency`. The
  v4 documentation (`dg-v4/reference/CreateInvoice`) defines
  `PayCampElement` with only `CampaignID` and `Sum` — `Currency` is not
  part of the wire-body and was never forwarded to the API. The option
  is removed entirely to make the CLI surface 1:1 with the docs.

## 0.3.14

**Fixed:**

- Reports drift checker now points at the canonical Yandex docs URLs
  (`/ru/type`, `/ru/period`, `/ru/fields-list`, `/ru/spec`) after Yandex
  retired the `/ru/reports/<page>` path layout and renamed `spec.html`
  to `spec`. The pre-existing `tests/reports_cache/raw/` had silently
  been captcha-poisoned for three of those pages (~14.6 KB Yandex
  SmartCaptcha gateway in place of real docs); cache is now refetched
  from the live canonical URLs and `spec.json` is byte-equivalent to
  the pre-migration snapshot except for one updated description string.
- Five `RESOURCE_MAPPING_V5[*]["docs"]` URLs that Yandex moved from the
  legacy `…/ru/<group>/<group>` to `…/ru/<group>` single-segment form
  (`dynamictextadtargets`, `dynamicfeedadtargets`, `reports`,
  `smartadtargets`, `vcards`). Closes #426.

**Added (drift protection):**

- `direct_cli/reports_coverage.py::fetch_reports_spec` and
  `direct_cli/wsdl_coverage.py::fetch_wsdl` / `fetch_live_wsdl` now
  refuse responses that look like a Yandex SmartCaptcha gateway (markers
  `showcaptcha`, `smartcaptcha`, `<title>Captcha`) or are suspiciously
  short. This prevents silently poisoning the docs/WSDL cache with
  rate-limited captcha HTML.
- `tests/test_api_coverage.py::TestReportsCoverage::test_reports_cache_files_are_real_content`
  and `TestWsdlCacheFreshness::test_wsdl_cache_files_are_real_content`
  guard the committed cache files against the same poisoning.
- `scripts/check_all_docs_urls.py` — health-checks every URL in
  `RESOURCE_MAPPING_V5` and `REPORTS_SPEC_URLS`. Hard-fails on
  redirect-to-captcha, canonical move (`Location` with a different path
  segment), 4xx, or captcha body; soft-warns on 5xx; paces requests to
  avoid Yandex rate-limit. Wired into `scripts/release_pypi.sh` as a
  mandatory pre-release gate together with `refresh_reports_cache.py`
  and a focused pytest pass.

**Contract** (`CLAUDE.md`):

- New rule "No URL literals outside the registry" — every Yandex
  docs/API URL is declared once in `RESOURCE_MAPPING_V5` or
  `REPORTS_SPEC_URLS`; importers reference the constant.
- New rule "Docs/cache freshness guard" — fetchers and cache files
  enforce minimum-size and no-captcha invariants.
- New section "PyPI Release" — documents the three pre-release health
  checks executed by `release_pypi.sh`.

**Breaking changes:**

- `direct ads get` flag `--text-ad-fields` is **renamed** to the
  WSDL-canonical `--text-ad-field-names` form matching the
  `TextAdFieldNames` request parameter declared by `AdsGetRequest`.
  The old `--text-ad-fields` form is no longer accepted — update
  scripts and automation accordingly. Closes #406.
- `direct campaigns add` / `direct campaigns update` and `direct
  strategies add` / `direct strategies update` now reject `--priority-goals`
  / `--priority-goal` values below 100,000 (0.1 unit in micro-currency).
  Per Yandex Direct API (add-text-campaign, strategies-types),
  `PriorityGoalsItem.Value` is `xsd:long` in advertiser currency
  multiplied by 1,000,000 — the same contract as `--budget`,
  `--average-cpa`, and other money flags after #399/#400. The error
  message suggests the micro-currency conversion (e.g. `Did you mean
  500000000?`). Negative values are also rejected up-front rather than
  reaching the API. Both parsers share a single
  `validate_priority_goal_value` helper. Closes #387.

**Added:**

- `direct sitelinks get` now exposes `--sitelink-field-names` for the
  separate WSDL `SitelinkFieldNames` request parameter
  (`SitelinkFieldEnum`: `Title`, `Href`, `Description`, `TurboPageId`).
  Previously only the top-level `--fields` (mapping to `FieldNames`)
  was available, so the nested `Sitelinks[]` projection could not be
  controlled from CLI.
- `direct keywordbids get` now exposes `--fields`,
  `--search-field-names`, and `--network-field-names` for the
  separate `FieldNames`, `SearchFieldNames`, and `NetworkFieldNames`
  request parameters declared by `KeywordBidsGetRequest`. Defaults
  from `COMMON_FIELDS` are preserved when flags are absent.
- Regression test `test_every_nested_fieldnames_param_has_cli_option`
  (`tests/test_api_coverage.py`) scans every cached WSDL `get`
  request type for `*FieldNames` parameters and verifies that each
  one has a matching kebab-case CLI option. Acknowledged remaining
  gaps are tracked in `NESTED_FIELDNAMES_EXCLUSIONS` and #402 so
  future additions cannot silently slip in.
- `direct feeds get` now exposes `--file-feed-field-names` and
  `--url-feed-field-names` for the separate WSDL `FileFeedFieldNames`
  (`FileFeedFieldEnum`: `Filename`) and `UrlFeedFieldNames`
  (`UrlFeedFieldEnum`: `Login`, `Url`, `RemoveUtmTags`) request
  parameters declared by `FeedsGetRequest`. Previously only the
  top-level `--fields` (mapping to `FieldNames`) was available, so
  the nested `FileFeed` / `UrlFeed` projections could not be
  controlled from CLI. Closes #412.
- `direct keywords get` now exposes
  `--autotargeting-settings-brand-options-field-names`
  (`AutotargetingBrandOptionsFieldEnum`: `WithoutBrands`,
  `WithAdvertiserBrand`, `WithCompetitorsBrand`) and
  `--autotargeting-settings-categories-field-names`
  (`AutotargetingCategoriesFieldEnum`: `Exact`, `Narrow`,
  `Alternative`, `Accessory`, `Broader`) for the separate WSDL
  `*FieldNames` request parameters declared by
  `KeywordsGetRequest`. Previously only the top-level `--fields`
  (mapping to `FieldNames`) was available, so the nested
  `AutotargetingSettings.BrandOptions` / `Categories` projections
  could not be controlled from CLI. Closes #413.
- `direct creatives get` now exposes
  `--cpc-video-creative-field-names`,
  `--cpm-video-creative-field-names`,
  `--smart-creative-field-names`, and
  `--video-extension-creative-field-names` for the four nested
  WSDL `*FieldNames` request parameters declared by
  `CreativesGetRequest` (`CpcVideoCreativeFieldEnum`,
  `CpmVideoCreativeFieldEnum`, `SmartCreativeFieldEnum`,
  `VideoExtensionCreativeFieldEnum`). Previously only the top-level
  `--fields` (mapping to `FieldNames`) was available, so the
  per-subtype projections could not be controlled from CLI.
  Closes #411.
- `direct clients get` now exposes `--contract-field-names`,
  `--contragent-field-names`, `--contragent-tin-info-field-names`,
  `--organization-field-names`, and `--tin-info-field-names` for
  the five nested WSDL `*FieldNames` request parameters declared
  by `ClientsGetRequest` (`ContractInfoFieldEnum`,
  `ContragentInfoFieldEnum`, `TinInfoFieldEnum`,
  `OrgInfoFieldEnum`, `TinInfoFieldEnum`). The command also gains
  `--dry-run` for parity with other read-path commands.
  Previously only the top-level `--fields` (mapping to `FieldNames`)
  was available, so the per-subtype ERIR projections could not be
  controlled from CLI. Closes #410.
- `direct agencyclients get` now exposes `--contract-field-names`,
  `--contragent-field-names`, `--contragent-tin-info-field-names`,
  `--organization-field-names`, and `--tin-info-field-names` for
  the five nested WSDL `*FieldNames` request parameters declared
  by `AgencyClientsGetRequest` (`ContractInfoFieldEnum`,
  `ContragentInfoFieldEnum`, `TinInfoFieldEnum`,
  `OrgInfoFieldEnum`, `TinInfoFieldEnum`). The command also gains
  `--dry-run` for parity with other read-path commands.
  Previously only the top-level `--fields` (mapping to `FieldNames`)
  was available, so the per-subtype ERIR projections could not be
  controlled from CLI. Closes #407.
- `direct adgroups get` now exposes eight additional
  `--*-field-names` flags for the separate WSDL `*FieldNames`
  request parameters declared by `AdGroupsGetRequest`:
  `--autotargeting-settings-brand-options-field-names`,
  `--autotargeting-settings-categories-field-names`,
  `--dynamic-text-ad-group-field-names`,
  `--dynamic-text-feed-ad-group-field-names`,
  `--mobile-app-ad-group-field-names`,
  `--smart-ad-group-field-names`,
  `--text-ad-group-feed-params-field-names`, and
  `--unified-ad-group-field-names`. Previously only the top-level
  `--fields` (mapping to `FieldNames`) was available, so the
  per-subtype ad-group projections could not be controlled from
  CLI. Closes #405.
- `direct ads get` now exposes sixteen additional `--*-field-names`
  flags for the separate WSDL `*FieldNames` request parameters
  declared by `AdsGetRequest`: `--cpc-video-ad-builder-ad-field-names`,
  `--cpm-banner-ad-builder-ad-field-names`,
  `--cpm-video-ad-builder-ad-field-names`,
  `--dynamic-text-ad-field-names`, `--listing-ad-field-names`,
  `--mobile-app-ad-builder-ad-field-names`,
  `--mobile-app-ad-field-names`,
  `--mobile-app-cpc-video-ad-builder-ad-field-names`,
  `--mobile-app-image-ad-field-names`,
  `--responsive-ad-field-names`, `--shopping-ad-field-names`,
  `--smart-ad-builder-ad-field-names`,
  `--text-ad-builder-ad-field-names`,
  `--text-ad-field-names`,
  `--text-ad-price-extension-field-names`, and
  `--text-image-ad-field-names`. Previously only the top-level
  `--fields` (mapping to `FieldNames`) and non-canonical
  `--text-ad-fields` were available, so the per-ad-subtype projections
  could not be controlled from CLI. Closes #406.

**BREAKING CHANGES:**

- `direct campaigns get` flags `--text-campaign-fields`,
  `--mobile-app-campaign-fields`, `--dynamic-text-campaign-fields`,
  `--cpm-banner-campaign-fields`, `--smart-campaign-fields`,
  `--unified-campaign-fields`,
  `--text-campaign-search-strategy-placement-types-fields`,
  `--dynamic-text-campaign-search-strategy-placement-types-fields`,
  `--unified-campaign-search-strategy-placement-types-fields`, and
  `--unified-campaign-package-bidding-strategy-platforms-fields`
  are **renamed** to their kebab-case WSDL-canonical `*-field-names`
  form (`--text-campaign-field-names`,
  `--mobile-app-campaign-field-names`, ...), matching the parameter
  names declared by `CampaignsGetRequest`. The old `--*-fields`
  forms are no longer accepted — update scripts and automation
  accordingly. Closes #409.

**Additional features:**

- `direct bidmodifiers get` now exposes thirteen additional
  `--*-adjustment-field-names` flags for the per-adjustment-subtype
  WSDL `*FieldNames` request parameters declared by
  `BidModifiersGetRequest`: `--ad-group-adjustment-field-names`,
  `--demographics-adjustment-field-names`,
  `--desktop-adjustment-field-names`,
  `--desktop-only-adjustment-field-names`,
  `--income-grade-adjustment-field-names`,
  `--mobile-adjustment-field-names`,
  `--regional-adjustment-field-names`,
  `--retargeting-adjustment-field-names`,
  `--serp-layout-adjustment-field-names`,
  `--smart-ad-adjustment-field-names`,
  `--smart-tv-adjustment-field-names`,
  `--tablet-adjustment-field-names`, and
  `--video-adjustment-field-names`. Previously only the top-level
  `--fields` (mapping to `FieldNames`) was available, so the
  per-adjustment projections could not be controlled from CLI.
  Closes #408.
- `direct strategies get` now exposes sixteen additional
  `--strategy-*-field-names` flags for the separate WSDL
  `*FieldNames` request parameters declared by `StrategiesGetRequest`,
  including `--strategy-average-cpa-field-names`,
  `--strategy-average-cpa-multiple-goals-field-names`,
  `--strategy-average-cpc-field-names`,
  `--strategy-maximum-clicks-field-names`,
  `--strategy-maximum-conversion-rate-field-names`,
  `--strategy-pay-for-conversion-field-names`, and the remaining
  per-campaign / per-filter strategy projections. The command also
  gains `--dry-run` for read-path payload tests. Previously only the
  top-level `--fields` (mapping to `FieldNames`) was available, so
  per-strategy-subtype projections could not be controlled from CLI.
  Closes #414.

Closes #360.

**Tests:**

- `tests/test_integration.py` now gracefully skips the seven read-only
  classes that rely on live-API probes (`TestReadOnlyAdGroups`,
  `TestReadOnlyAds`, `TestReadOnlyKeywords`,
  `TestReadOnlyDynamicFeedAdTargets`, `TestReadOnlyLeads`,
  `TestReadOnlyBusinesses`, `TestReadOnlyAdVideos`) when the probe
  raises — previously a temporary API outage crashed `setUpClass`
  with an opaque traceback.
- `invoke_get` in `tests/test_integration.py` now passes the resolved
  test credentials as explicit `--token`/`--login` flags so the
  integration suite cannot silently fall through to a developer's
  active `direct auth` profile (priority 1 in the CLI credential
  chain wins over the profile, matching CLAUDE.md guidance).
- `tests/test_comprehensive.py` slimmed down: `TestCLIHelp` (full
  duplicate of `tests/test_cli.py`) removed; the unique
  `TestCommandsRegistered`, `TestUtils`, `TestOutputFormatters`,
  `TestAuth`, and `TestErrorHandling` classes are kept.
- `tests/test_smoke_matrix.py` no longer hard-codes
  `total_cli_subcommands == 144` or `wsdl_operations == 112`. Counts
  are derived from the live Click registry and parsed WSDLs.
- `tests/test_sandbox_write_audit.py` no longer hard-codes
  `total == 83`. The count derives from `commands_for_category`.

Closes #396.

## 0.3.13

**Breaking changes:**

- `direct campaigns add` and `direct campaigns update` now require all
  bidding-strategy money flags to be passed directly in micro-rubles,
  matching the existing `--budget`, `--average-cpa`, `--bid-ceiling`, and
  `--filter-average-cpc` contract. The CLI no longer accepts decimal currency
  values or performs unit conversion for campaign money
  inputs. Closes #399.
- `direct ads add` and `direct ads update` now apply the same API-native
  micro-ruble contract to `--price-extension-price` and
  `--price-extension-old-price`; price-extension values are no longer parsed
  as decimal currency amounts.

## 0.3.12

**Added:**

- `direct ads update` now exposes `--callouts-add`, `--callouts-remove`,
  and `--callouts-set` for managing the
  `TextAdUpdateBase.CalloutSetting` field
  (`ext:AdExtensionSetting`). Each flag accepts a comma-separated list
  of `CALLOUT`-type ad-extension IDs; `--callouts-set` replaces the
  full callout list and is mutually exclusive with the incremental
  `--callouts-add` / `--callouts-remove` pair (enforced via
  `click.UsageError` before any request is built). Flags are
  TEXT_AD-only — per-subtype validation rejects them on `TEXT_IMAGE_AD`
  / `MOBILE_APP_AD` with the standard "not compatible with --type"
  message. Empty CSV input is rejected up-front rather than silently
  producing a no-op payload. Closes #238.
- `direct adgroups add` and `direct adgroups update` now expose
  `--tracking-params` for the top-level `AdGroup*.TrackingParams`
  field. Values are limited to the documented 1024-character maximum;
  `update` does not require `--type` because the field belongs to the
  ad group item itself, not a subtype block. Closes #242.
- `direct adgroups add` and `direct adgroups update` now expose
  `--negative-keywords` and `--negative-keyword-shared-set-ids` for
  `NegativeKeywords.Items` and `NegativeKeywordSharedSetIds.Items`.
  Empty list input is rejected, shared-set IDs are parsed as integers,
  and `update` treats either flag as a meaningful field for the
  no-op guard. Closes #243.
- `direct ads update --type TEXT_AD` now exposes
  `--video-extension-creative-id` for `TextAd.VideoExtension.CreativeId`
  and `--price-extension-price`, `--price-extension-old-price`,
  `--price-extension-price-qualifier`, and
  `--price-extension-price-currency` for `TextAd.PriceExtension`.
  These flags are TEXT_AD-only and are rejected on other ad subtypes
  before any request is built. Closes #245.
- `direct vcards add` now exposes `--instant-messenger-client` and
  `--instant-messenger-login` for `InstantMessenger.MessengerClient`
  and `InstantMessenger.MessengerLogin`, plus the six
  `--point-on-map-*` coordinate flags for `PointOnMap`. Partial
  `InstantMessenger` or `PointOnMap` input is rejected with
  `click.UsageError` so required nested WSDL fields are not omitted.
  Closes #246.
- `direct feeds add` and `direct feeds update` now expose
  `--remove-utm-tags`, `--feed-login`, and `--feed-password` for
  `UrlFeed.RemoveUtmTags`, `UrlFeed.Login`, and `UrlFeed.Password`.
  `feeds update` also exposes `--clear-feed-login` and
  `--clear-feed-password` for the nillable credential fields, with
  mutual-exclusion checks against the corresponding set flags.
  `FileFeed` upload/base64 support was split to follow-up #264.
  Closes #253.
- `direct retargeting add` and `direct retargeting update` now expose
  `--description` for the optional retargeting-list `Description`
  field. Description input is validated against the documented maximum
  length before building the request, and update-only description
  changes satisfy the no-op guard. Closes #256.
- `direct sitelinks add` now supports `TurboPageId` for
  `SitelinkAddItem.TurboPageId` through the canonical `--sitelink`
  pipe spec by accepting an optional fourth segment after
  `Title|Href|Description`. Rows must provide either `Href` or
  `TurboPageId`, so Turbo-only sitelinks are accepted without relaxing
  empty-row validation. Closes #257.

**Changed:**

- WSDL parity now includes a soft optional-field audit for issue #239.
  `scripts/build_wsdl_optional_field_audit.py --check` regenerates and
  compares `tests/WSDL_OPTIONAL_FIELD_AUDIT.md`, covering cached mutating
  WSDL item fields at unbounded nesting depth. Confirmed `minOccurs=0`
  gaps are tracked as linked `missing_followup` rows instead of being
  invisible to the required-field gate.

## 0.3.11

**Added:**

- `direct campaigns add` and `direct campaigns update` now expose
  `--tracking-params` for the campaign-level tracking query string
  (`TextCampaign` / `DynamicTextCampaign` / `SmartCampaign` `.TrackingParams`).
  `campaigns update` gained an optional `--type` discriminator —
  required when `--tracking-params` is set, validated against
  the three subtypes supported by the CLI. Backward compatible:
  existing `campaigns update --id N --name X` calls without `--type`
  keep working unchanged. Closes #230.
- `direct v4account account-management` now supports `--action Get`,
  `Deposit`, `Invoice`, and `TransferMoney` in addition to `Update`,
  matching the official v4 Live docs
  (<https://yandex.ru/dev/direct/doc/dg-v4/reference/AccountManagement-docpage/>).
  `Get` is read-only and accepts optional `--logins` / `--account-ids`
  filters. `Deposit`, `Invoice`, and `TransferMoney` are financial
  mutations: they need `--finance-token` (or `--master-token` +
  `--operation-num` + `--finance-login`) and respect the existing
  dry-run-unless-sandbox rule. A Click-side allow-list rejects flags
  that do not belong to the chosen action before any body is built.
  Refs #125.

**Fixed:**

- `direct v4 *` command wrappers now let `click.ClickException`
  (including `UsageError` from `call_v4` shape validation) propagate to
  Click instead of swallowing it in the generic `except Exception`.
  Shape-validation errors keep their usage hint and exit with code 2,
  matching Click's contract; non-Click runtime errors still surface
  through `print_error` + `Abort` (exit 1). Closes #227.

**Breaking changes:**

- `direct v4finance get-credit-limits` no longer accepts `--logins`; the
  request body now omits `param` per the official v4 Live docs
  (<https://yandex.ru/dev/direct/doc/dg-v4/reference/GetCreditLimits.html>),
  which define the body as `method`, `finance_token`, and `operation_num`
  only. Refs #125.

## 0.3.10

**Added:**

- `direct changes check` now exposes all three mutually-exclusive ID
  filters from the WSDL — `--campaign-ids` (≤3000), `--ad-group-ids`
  (≤10 000) and `--ad-ids` (≤50 000); exactly one is required and the
  mutex is enforced via `click.UsageError` (exit code 2) before any
  request is built. `--fields` is now validated against the
  `CheckFieldEnum` (`CampaignIds`, `AdGroupIds`, `AdIds`,
  `CampaignsStat`); unknown values, empty / comma-only inputs and the
  WSDL `minOccurs=1` violation are caught up-front. Refs: Closes #228.
- `direct sitelinks add` accepts `\|` as a literal pipe inside
  `--sitelink` spec strings, so UTM templates like
  `cid|{campaign_id}|gid|{gbid}` survive parsing. Two new structural
  sources mirror the `keywords.add` #218 pattern:
  `--sitelink-json '<JSON-array>'` (inline) and
  `--sitelinks-from-file <path.jsonl>` (one object per line); sources
  are mutually exclusive. Unknown JSON keys are rejected with the
  offending key surfaced (no silent data loss), and missing
  `Title`/`Href` rows are rejected with the row index. Refs:
  Closes #221, Closes #220.
- `direct v4 *` commands now validate request body shape against
  `V4_METHOD_CONTRACTS` before sending. Documented param shapes
  (`PARAM_ARRAY` / `PARAM_OBJECT` / `PARAM_OPTIONAL_OBJECT` /
  `PARAM_SCALAR`) raise `click.UsageError` on mismatch — the request
  never reaches the network. Undocumented-shape methods are split by
  contract safety: `SAFETY_READ` (e.g. `GetKeywordsSuggestion`)
  emits a stderr warning and proceeds; `SAFETY_WRITE` /
  `SAFETY_DANGEROUS` (e.g. `PayCampaignsByCard`) fail-closed with a
  remediation pointer to `V4_METHOD_CONTRACTS`. Refs: Closes #182.
- Regression tests that lock down subtype validation invariants from
  the `#210` umbrella repro matrix. Nine new `SILENT_LOSS_PROBES` in
  `tests/test_wsdl_parity_gate.py` cover per-type rejection across
  `campaigns add`, `adgroups add`, `ads add`, `bidmodifiers add` and
  `strategies add` (test-only — the corrected rejection behavior was
  shipped earlier in 0.3.9 via #198 audit follow-up PRs). Three new
  non-regression tests in `tests/test_dry_run.py` lock down
  `strategies update` field aliases (`AverageCpcPerFilter →
  FilterAverageCpc`, `PayForConversion → Cpa`) and confirm that
  `AverageCpa` update without `--goal-id` stays WSDL-valid
  (`GoalId` is `minOccurs=0` on update). Refs: Closes #210.

**Fixed:**

- `direct keywords add` in bulk mode (`--from-file` / `--keywords-json`,
  shipped in 0.3.9 / #218) now surfaces per-item `Errors` instead of
  swallowing them and exiting 0 with raw JSON. The per-chunk loop now
  calls `raise_for_api_result_errors` and the final response goes
  through `format_output`, so the 8800 Client-Login guidance and the
  full `Errors` payload propagate through the existing exception
  handler. The partial-success diagnostic ("these keywords were
  already created in Yandex Direct") only lists items Yandex actually
  accepted. Refs: Closes #211.
- `direct_cli/auth.py::_write_json` no longer leaks a file descriptor
  when `chmod` fails between `tempfile.mkstemp` and `os.fdopen`.
  Descriptor ownership is now tracked via a sentinel; cleanup errors
  in `os.close` / `os.unlink` use `contextlib.suppress(OSError)` so
  the original exception is preserved. Refs: Closes #154.

## 0.3.9

**Added:**

- `direct keywords add` now supports batch mode via `--from-file PATH`
  (JSONL, one keyword object per line) or `--keywords-json '[…]'`
  (inline JSON array). The CLI splits input into chunks of 10 — the
  Yandex Direct API limit for `keywords.add` documented at
  https://yandex.ru/dev/direct/doc/dg/objects/keyword.html — preserves
  input order, and merges `AddResults` from every chunk into a single
  response. Item-level errors do not abort the batch. If a chunk-level
  exception breaks the loop, already-created Ids are printed to stderr
  with a "Partial success before failure" header so a retry doesn't
  duplicate them. Pre-flight warning when any AdGroupId in the input
  exceeds the per-ad-group limit of 200 keywords (the API rejects the
  excess with per-item errors; warning surfaces this before any chunk
  is sent). Row keys use WSDL CamelCase (`Keyword`, `AdGroupId`,
  `Bid`, `ContextBid`, `UserParam1`, `UserParam2`); unknown keys are
  rejected with the row number, and JSON booleans are explicitly
  rejected to prevent silent `True → 1` coercion. `--adgroup-id` is
  optional in batch mode and acts as a default, overridable per row.
  `--dry-run` prints the first chunk's payload alongside
  `{chunks, totalItems, chunkSize}`. Single-item mode (`--keyword`)
  is unchanged (#203).
- `direct campaigns add` typed flags for CPA strategies and
  cross-cutting `CampaignAddItem` fields: `--goal-id` (single
  Metrika goal), `--crr` (CRR percentage for
  `PAY_FOR_CONVERSION_CRR`),
  `--priority-goals goal_id:value,…` (multi-goal CPA via
  WSDL `PriorityGoalsArray`), `--average-cpa MICRO_RUBLES`,
  `--bid-ceiling MICRO_RUBLES`, `--counter-ids`
  (TextCampaign/DynamicTextCampaign), `--notification JSON`
  (`CampaignBase.Notification` with `SmsSettings`/`EmailSettings`
  shape validation), `--time-targeting JSON`
  (`CampaignAddItem.TimeTargeting` with `HolidaysSchedule`
  shape validation). Strategy-subtype compatibility is enforced
  via `UsageError` at CLI level both ways: WSDL-incompatible flags
  are rejected (e.g. `--average-cpa` for `HIGHEST_POSITION`,
  `--crr` outside `PAY_FOR_CONVERSION_CRR`,
  `--bid-ceiling` for `PayForConversionCrr` /
  `PayForConversionMultipleGoals`), and WSDL `minOccurs=1`
  fields are demanded up-front (e.g. picking `AVERAGE_CPA`
  without `--average-cpa`+`--goal-id`, or `PAY_FOR_CONVERSION_CRR`
  without `--crr`+`--goal-id`, or `*_MULTIPLE_GOALS` without
  `--priority-goals`, all fail at the CLI instead of the API).
  Closes #204.

**Notes:**

- Issue #204 also requested `--goals` (array) and
  `--network-settings`; both were dropped after WSDL audit. Yandex
  `Strategy*Add` complex types declare only scalar `GoalId`, so
  multi-goal CPA is shipped through `--priority-goals` instead
  (correct WSDL path: `TextCampaign.PriorityGoals.Items[].GoalId/Value`).
  No `NetworkSettings` field exists on `CampaignAddItem` /
  `TextCampaignAddItem` / `DynamicTextCampaignAddItem` /
  `SmartCampaignAddItem` in the current `campaigns.xml` WSDL.

**Fixed:**

- Refreshed `TestWriteFeeds` and `TestWriteSmartAdTargets` VCR cassettes against a real sandbox, dropped the `_FEED_REGRESSION_PATTERNS` skip workaround, and updated `sandbox_feed` / `sandbox_smart_adgroup` fixtures to pass the now-WSDL-required `--business-type RETAIL` (FeedAddItem) and `--counter-id` (SmartCampaignAddItem). Tests now skip only on genuine sandbox limitations, not on the missing-option proxy that the workaround papered over (#206, fallout from #201). Test invocation now also passes `--login` and prefers env vars over an active `direct auth` profile, matching the inversion documented in CLAUDE.md.
- WSDL parity gate now fails fast when `COMMAND_WSDL_MAP` points at a container that does not exist in the WSDL request schema. The previous skip-on-empty-required-list silently masked typo'd container names (#206, Copilot follow-up from #205).
- `WSDL_FIELD_TO_CLI_OPTION` no longer references the non-existent generic `--file` flag. `SourceType` maps to `{--url}` and `ImageData` maps to `{--image-data, --image-file}`, matching the real CLI surface (#206, Copilot follow-up from #205).
- `direct bidmodifiers set --help` no longer advertises the rejected `--campaign-id`/`--type` legacy path; the rejection now happens via an eager Click callback (same pattern as deprecated `keywords update` options), preserving the existing `UsageError` message for regression coverage (#206, Copilot follow-up from #214).

**Refs:** Closes issues #122, #138, #198, #202, #203, #204, #206, #207.

## 0.3.8

**BREAKING CHANGES:**

- `direct ads update` now requires `--type {TEXT_AD,TEXT_IMAGE_AD,MOBILE_APP_AD}`. Scripts that called `ads update` with only field flags will fail with `Missing option '--type'`. Mirrors the WSDL one-of choice between TextAd/TextImageAd/MobileAppAd update subtypes (PR #197).
- `direct ads add --type TEXT_IMAGE_AD` rejects `--title/--text` (TEXT_IMAGE_AD has no such WSDL fields). `direct ads update --status` rejected — use `ads suspend/resume/archive/unarchive` for status changes (PR #190).
- `direct ads add --type MOBILE_APP_AD --href` rejected — MobileAppAd uses `--tracking-url`, not `--href` (PR #196).
- `direct feeds add` now requires `--business-type {RETAIL,HOTELS,REALTY,AUTOMOBILES,FLIGHTS,OTHER}`. Mirrors WSDL FeedAddItem.BusinessType (minOccurs=1) (PR #201).

**Schema gate — mutating ops parity:**

- Extended the WSDL `*FieldNames` schema gate (introduced for `get` in 0.3.7) to mutating operations (`add/update/set/setBids/lifecycle`). Added per-operation waiver granularity via `SCHEMA_GATE_OPERATION_WAIVERS` (PR #181).
- Promoted dynamicads, bidmodifiers add/set, adimages/advideos/vcards add (media payloads), adextensions/retargeting/feeds.add typed fixtures to `PAYLOAD_CASES` (PRs #184, #185, #187, #188).
- Added MOBILE_APP_AD branch to `ads add` mirroring WSDL `MobileAppAdAdd` (PR #190).
- `bidmodifiers.delete` correctly classified as a real destructive WSDL operation and added to schema gate (PR #194); the earlier "Helper/legacy surface" rationale was a mis-classification — see post-mortem in #199 / PR #200.

**Strict WSDL parity policy:**

- Documented "Strict WSDL parity" principle in `CLAUDE.md`: `DRY_RUN_PAYLOAD_EXCLUSIONS` may only contain entries from five legitimate categories (read-path `*.get`, runtime-deprecated, v4-not-in-v5-wsdl, custom non-RPC endpoints, methods covered by `tests/test_dry_run.py`). New guard test `test_dry_run_exclusions_have_no_helper_or_legacy_rationale` fails CI if any rationale uses banned phrases (PR #200).

**Integration test coverage:**

- Added read-only sandbox integration tests for `changes`, `keywordsresearch`, `balance` (PR #186).
- Added v5 write integration coverage for `strategies` lifecycle, `retargeting update`, `bids get/set-auto`, plus `auth status/list` read-only tests (PR #189).
- Re-recorded TestWriteBidsRead cassettes against live API and rewrote host to sandbox so the bids endpoints get real coverage in replay mode (PR #193).

**CI infrastructure:**

- Switched Claude code-review GitHub Action from default (Sonnet 4.5) to Claude Opus 4.7 for deeper PR review (PR #192).

**Refs:** Closes issues #118, #136, #137, #175, #176, #180, #183, #191, #199.

## 0.3.3

**BREAKING CHANGE:** OAuth profiles created before 0.3.3 (without `refresh_token` and `expires_at`) are no longer accepted. Any such profile will fail immediately with an "incomplete profile" error. Run `direct auth login --profile <name>` to re-authenticate and create a valid 0.3.3 profile.

- Added refresh token persistence for OAuth profiles.
- Added automatic OAuth access token refresh before expiry.
- Added `expires_in` details to `direct auth status`.
- Added JSON output for `direct auth status`.
- Kept `direct auth login --oauth-token` as a manual access-token import without auto-refresh.
