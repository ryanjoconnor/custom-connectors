# How the connectors work

Three codebases, all Python, each a connector built on the MCP library's FastMCP and talking to Claude over standard input and output. The desktop app starts each one as a small process on my Mac when a session needs it. This page goes one level deeper than [the README](../README.md): what each connector does, how it signs in, and how the pieces around it (Terminal, a second computer, the app's config) are kept honest.

## The Google connector

One program serves six Google accounts. It is a core, holding the Gmail and Calendar basics and the sign-in, plus five modules. Each module registers its tools with the core and never imports it, so a new family of tools is a new file.

| Family | Tools | Where |
|---|---|---|
| Gmail | 24 | the core, plus a module for forwarding, filters, signature and the vacation responder |
| Calendar | 9 | the core, plus a module for listing calendars, free/busy and open slots |
| Drive | 10 | a module, with Docs (2) and Sheets (3) |
| Contacts and Tasks | 7 | a module |
| Analytics and Tag Manager | 13 | a module that loads only where the account's sign-in granted those permissions |

That is 55 tools for an account without Analytics and 68 with it.

**What took care to get right:**

- **Replies that stay in their thread.** Gmail's API takes a whole raw message and leaves threading to you. A reply carries the original's RFC 2822 Message-ID in `In-Reply-To` and adds it to the `References` chain; Gmail's own message id sends fine and still breaks the thread in the other person's mail client.
- **Reply-all.** Built from the newest message in the thread: Reply-To beats From, everyone else on To and Cc moves to Cc, my own address is dropped, nobody is listed twice, and anyone the agent added is kept. Replying to my own message keeps everyone I wrote to on copy. All of it is [in the excerpts](../excerpts/mail.py), with tests.
- **Every message has two bodies.** Plain text and HTML, as `multipart/alternative`, because some clients show a blank message for HTML alone. With attachments it becomes `multipart/mixed`. Forwarding re-attaches the original's files and can stop at a draft.
- **Labels by name.** An agent can say "starred", "Waiting on them" or a label id, in any case, and gets back the names that matched nothing. Archive, read, unread, star and unstar are built in, and changes to many messages go in batches of 1,000.
- **Open meeting times.** Free/busy across several calendars returns only busy blocks, so the connector turns them into slots on a 15-minute grid, inside working hours and never across midnight. [In the excerpts](../excerpts/calendar_slots.py).
- **Drive files an agent can read.** Search covers shared drives. Google Docs and Slides come back as text, Sheets as CSV and Drawings as images; anything else is saved to disk. Sheets read back as a table and can be overwritten or appended to.
- **Analytics in one line.** Reports take filters like `pagePath=~/champions` and `country==Canada`, turned into the nested form the API wants. [In the excerpts](../excerpts/analytics_filter.py). Tag Manager can update tags, triggers and variables, then version and publish; the publish tool tells the agent to wait for my explicit request.

**Signing in.** Each account signs in once per computer through the browser, and keeps a long-lived sign-in (a refresh token) in the desktop app's config. On every call the connector trades it for a fresh short-lived one. That costs about a tenth of a second, invisible in conversation, and there is no cached token to go stale. Re-signing an account asks Google itself which address signed in and which permissions were granted, and refuses to save if either is wrong.

**When Google is busy.** On a rate-limit answer it waits 1, 2, 4, 8 and 16 seconds before giving up. Calls time out after 30 seconds, Drive reads after 120 and uploads after 300.

## The HubSpot connector

24 tools in five groups: contacts (6), engagement (2), logging outreach emails (6), deals (3) and CRM properties (7). It was built as the shared contract for my prospecting agents, so its tool names and inputs are locked: a change adds an alias and never renames.

- **Outreach, reconciled.** A drafted email is logged on the contact as scheduled, then marked sent or failed. The agent's notes on it (which draft, which touch, which angle, why) travel with the record.
- **Never the same content twice.** Each contact carries a log of the pieces it has been sent.
- **History.** Any property's change history on a contact, on request.
- **Properties.** Create, list, read and update CRM properties on any object, in batches too. Updating a dropdown replaces its whole option list, and the tool says so.
- **A fixed field list.** A contact read returns a set list of fields, mirrored from one property group in HubSpot. Naming just the fields a job needs is 10 to 15 times cheaper in tokens on batch work.

It signs in with one key. On the main Mac that is a private app's key; a second computer gets a key of its own, never a copy.

## The LinkedIn connector

9 tools: sign-in status, ad accounts, campaigns, ad results (by campaign, ad, company or job title), conversion rules (list, create, attach to a campaign), server-side conversion events, and one raw-request tool for anything else.

- **Conversions, both kinds.** Rules for LinkedIn's website tag, and rules fed from the server. Server-side events hash the email (SHA-256, lower-cased) on my Mac before anything leaves it, and are signed with their own non-expiring token, separate from the sign-in.
- **No spending.** Nothing creates, starts or re-budgets a campaign, and the raw-request tool may touch spend only with my explicit OK.
- **Sign-in.** The browser sign-in comes back to a local address with a check that the answer belongs to this request. The keys live in a private file in my home folder, never in the connector's folder, and the sign-in renews itself when it is within a day of expiring.
- **Permissions are all or nothing.** Asking LinkedIn for a different set of permissions cancels every earlier sign-in, so there is an option to ask for exactly the current set, and a check that asks LinkedIn what was actually granted.

## When the app rewrites its config

The desktop app keeps every connector's entry, keys included, in one config file, and it sometimes writes that file from an older copy it holds in memory. Entries have vanished and sign-ins have reverted, at least five times since October 2026. So:

- Every intended change to an entry also saves a dated, labelled copy of that entry.
- One command restores a single entry from its newest copy, after making its own safety copy, and touches nothing else in the file.
- LinkedIn's version refuses to run while the app is open, because the app would overwrite it. If it cannot tell whether the app is open, it assumes it is.
- Terminal's stand-in uses the newest saved copy if the app has dropped an entry, so Terminal keeps working in the meantime.

## The Terminal bridge, step by step

1. A `claude` shell function hands Claude Code the list of connectors when it is started bare or with a flag first. Anything else (`claude mcp ...`, `claude update`, a one-off prompt) passes through untouched.
2. That list holds no keys: each line runs the bridge with the connector's name.
3. The bridge decides who is asking, from the session that started it: the desktop app says so in its environment, a person's session has a terminal attached, and a script may opt in by name. Anything else is refused. [In the excerpts](../excerpts/session_gate.py).
4. It reads the app's live entry for that name (or the newest saved copy) and replaces itself with the real program, keys and all.
5. It writes one line to a log: when, which connector, who asked, from which folder. Never a key. The log is capped at about 400 KB.

A `check` command reports whether all of this holds, and `register` repairs it, including removing any connector the app serves from Claude Code's shared list, where it would replace the app's copy.

## The second computer, step by step

The setup script uses only Python's standard library, so the Mac's own Python runs it on a bare machine.

1. **Guard.** If the scheduled jobs are present, it stops: two copies would send every customer email twice. It turns them off only when I confirm this is the second computer.
2. **Tools and code.** It checks Git, GitHub's command line and Python's package manager, then clones or updates the three connectors, the skills and my global rules, and builds each connector from its lock file.
3. **Sign-in.** Each Google account and LinkedIn in the browser; HubSpot with a key made for this computer, which it refuses if it is the main Mac's. The app keys that identify my apps to Google and LinkedIn come from a file made on the main Mac with `openssl` (AES-256, 600,000 rounds of key stretching). The passphrase goes in through a private channel rather than the command line, where other processes could see it, and the file is decrypted once as a check before it is saved.
4. **Register and prove.** It writes Terminal's list, then starts all eight connectors the way a session does and makes one read-only call with each.
5. **Stay current.** A hook runs a short update as each Claude session starts, at most every 10 minutes. It detaches from the session, takes a lock, and only fast-forwards: a copy with unsaved edits, or one that has moved on its own, is left alone.

Every line the script prints passes through a filter that replaces every key it has seen with `[hidden]`, longest first. [In the excerpts](../excerpts/keys.py).

## How a change ships

The app runs each connector from its folder on my Mac, so a saved edit is live at the next restart whether GitHub has it or not. Each change is therefore tested by starting the connector and making a real call, written into the changelog, checked for secrets and pushed straight to the main branch in the same sitting. With two computers, one changes a connector at a time: pull first, push when done, never force.

## Limits I know about

- **No automated tests in the connectors.** Changes are proven with live calls and recorded in prose. The tests in [excerpts/](../excerpts/) were written for this repo.
- **Google retries only rate limits,** not server errors, and does not read Google's own advice on how long to wait.
- **HubSpot does not retry at all,** searches take one group of filters with one value each, and results are not paged. For anything beyond its contract, my agents call HubSpot's API directly.
- **The app can still drop an entry.** Putting it back is one command, but someone has to notice first.
- **The gate guards against accidents, not attackers.** It reads the asking session's environment from the process list. Something hostile already running as me on my Mac could pretend; a scheduled job that was never meant to have the connectors will not get them by mistake.
