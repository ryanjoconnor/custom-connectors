<img src="assets/hero.svg" width="100%" alt="Custom Connectors: eight connectors I built so my agents can do the actual work. Pipes run from Claude, in the desktop app and in Terminal, to eight connectors. One pipe goes to a single Google codebase, 55 tools or 68 with Analytics, which branches to six Google accounts: Work, Personal, Podcast, Ski club, Startup and Household. Two more go to HubSpot, the CRM, with 24 tools, and LinkedIn, ads, with 9 tools. Every one runs on my Mac, and no key is in Git.">

Custom Connectors are the eight connectors my Claude sessions use to work in my real accounts: six Google accounts served by one codebase, my HubSpot CRM, and LinkedIn's ads platform. A connector (an MCP server, in the jargon) is a small program that hands Claude a set of tools, such as "search this inbox", "find a time when all three of us are free" or "log this email on the contact", each acting in one account. I wrote all three codebases in Python with Claude Code, and they run on my Mac for the desktop app, for Terminal and, since November, for a second computer.

> **Published as a write-up, with excerpts.** The connectors hold the keys to my accounts, so their own repositories stay private. [excerpts/](excerpts/) has five pieces of their code, copied with the logic unchanged, and 36 tests you can run with nothing installed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/custom-connectors/raw/main/assets/stats-dark.svg">
  <img src="assets/stats-light.svg" alt="8 connectors: 6 Google, HubSpot and LinkedIn. 101 tools across three codebases. 6 Google accounts served by one codebase. 1 command sets up a second computer. 0 keys in Git, across 36 commits." width="100%">
</picture>

<details>
<summary><b>The systems, and the rest of the numbers</b></summary>

| | |
|---|---|
| **Built** | HubSpot first, then Google on 9 April 2026, its sixth account on 9 November, and LinkedIn on 18 November. The Terminal bridge and the second-computer setup on 19 November |
| **Code** | About 10,400 lines of Python in three repositories: Google 6,900, HubSpot 2,800, LinkedIn 670. The second-computer setup uses only Python's standard library |
| **Tools** | 101 distinct. Google 55, or 68 with Analytics and Tag Manager; HubSpot 24; LinkedIn 9 |
| **Accounts** | 6 Google accounts on 5 Google Cloud projects, 1 HubSpot account, 1 LinkedIn member with its ad accounts |
| **History** | 36 commits across the three repositories, HubSpot's from April 2026. Google's changelog goes back further than its Git history, which starts on 13 October |
| **Runs** | On my Mac, started by the Claude desktop app; from Terminal and on a second computer since 19 November 2026 |
| **Tests** | None in the connectors themselves. Every change is checked by starting the connector and making a real call, and the changelog records it. The excerpts here carry 36 tests written for this repo |

</details>

## The problem it solves

My work runs across six Google accounts: my work account, my personal one, a podcast, a ski club, a startup and our household. My agents needed to work in any of them, side by side, and never act in the wrong one. They also needed the CRM and LinkedIn's ad reporting, and they needed all of it in the desktop app, in coding sessions started from Terminal and on a second computer.

Three rules came with that: an agent must always know which account it is in, a key must never land in GitHub, and nothing that runs unattended may pick up a way to send mail.

## One codebase, six accounts

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/custom-connectors/raw/main/assets/accounts-dark.svg">
  <img src="assets/accounts-light.svg" alt="One codebase, six accounts. On the left, one copy of the Google connector's code: the core with Gmail and Calendar, 21 tools; Gmail extras, 9; Calendar extras, 3; Drive, Docs and Sheets, 15; Contacts and Tasks, 7; and, dashed, Analytics and Tag Manager, 13, loaded only where its switch is on. That one copy fans out to six entries in the app's config: Work, Personal, Podcast, Ski club, Startup and Household, each with its own sign-in and an Analytics switch, on for four and off for two. On the right, what an agent sees: the connector's instructions open with ACCOUNT: Work. Every tool here reads from and sends as this account only. A result reads Message sent successfully, tagged Work." width="100%">
</picture>

The Google connector is one program with a core and five modules. Each module hands its tools to the core and never reaches into it, so a new family of tools is a new file, not an edit to a 2,000-line one. The Analytics and Tag Manager module loads only where an account's sign-in granted those permissions.

Each account is an entry in the desktop app's config: the same launch command with its own keys, its own label and that one switch. The label opens the connector's instructions ("ACCOUNT: Work. Every tool here reads from and sends as this account only.") and closes the heading of every result, so with six Google connectors open at once an agent can always tell which one it is holding.

Adding an account is one command. It signs the account in through the browser, checks with Google which address signed in and which permissions it granted (Google's own answer, not the sign-in's record of it), builds the entry and saves it, and prints no key.

## The Terminal bridge

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/custom-connectors/raw/main/assets/bridge-dark.svg">
  <img src="assets/bridge-light.svg" alt="The Terminal bridge. A Claude Code session started from Terminal reads Terminal's list, one line per connector and no keys. The gate asks who is asking. The connector then reads the desktop app's entry at the moment it starts; the app's config holds the keys, read and never copied, and if the app dropped the entry, the newest saved copy is used. Then it becomes the connector, the same program with the same keys. Under the gate: the desktop app started it, a person at a terminal, a script that opted in, all allowed; nobody watching, refused. The first try put these lines where desktop sessions read them too, and each new session started 7 or 8 servers of its own; fixed the same day. Every start and refusal is one line in a log, with no secret in it." width="100%">
</picture>

Until 19 November 2026, a Claude session started from Terminal had none of these connectors: the desktop app and Claude Code keep separate lists. Copying the entries across would have meant copying the keys, and a copied HubSpot key had already gone stale that way once. So Terminal's list holds no keys at all. Each line starts a small stand-in that, at the moment the connector starts, reads the desktop app's live entry and then becomes the real program with the real keys. A renewed sign-in reaches Terminal by itself.

Before it does any of that, it checks who is asking. The desktop app's sessions and a person at a terminal get the connectors. A scheduled job does not, unless its own script opts in, because the scheduled jobs on my Mac run Claude with every permission and some of them read mail from strangers. The [gate itself](excerpts/session_gate.py) is in the excerpts, with tests.

The first version, that morning, put these lines in a list the desktop app's sessions read too, and each new desktop session quietly started seven or eight servers of its own instead of sharing the app's. The log the bridge keeps showed it the same morning, and it was fixed that day.

## A second computer in one command

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/custom-connectors/raw/main/assets/second-dark.svg">
  <img src="assets/second-light.svg" alt="A second computer: one command sets it up, with its own keys, never a copy. Guard: it stops if the scheduled jobs are on this computer. Fetch: the connectors, the skills and my rules, from GitHub. Build: each connector from its lock file. Sign in: its own keys, and the main Mac's key is refused. Register: Terminal's list of connectors. Prove it: it starts all 8 and makes one read-only call each. Once, on the main Mac, the app keys go into one file locked with a passphrase and carried by AirDrop to the sign-in step: app keys only, no account's sign-in. Then each Claude session start pulls updates, at most every 10 minutes." width="100%">
</picture>

One script, standard library only, brings a new computer to the same connectors, skills and rules as my main Mac, signed in with that computer's own keys:

- **It stops before anything can run twice.** If the scheduled jobs came across with the computer, two copies would send every customer email twice, so it stops until I say this is the second computer.
- **Each computer signs in for itself.** Google gives each computer its own sign-in to each account. HubSpot gets a key made for that computer, and if the key pasted is the main Mac's, the script recognises it and refuses it. LinkedIn is asked for exactly the same permissions as on the main Mac, because asking for a different set cancels every earlier sign-in.
- **Only app keys travel.** The keys that identify my apps to Google and LinkedIn go in one file on the main Mac, locked with a passphrase (AES-256, 600,000 rounds), and carried across by AirDrop. No account's sign-in is ever in it.
- **It proves the result.** It starts all eight connectors the way a Claude session would and makes one read-only call with each.
- **It stays current without a scheduled job.** Each time a Claude session starts, the computer pulls updates, at most every 10 minutes, and leaves alone any copy with unsaved edits.

Every line the script prints passes through a filter that hides every key it knows. That filter, and the two ways it tidies a pasted key, [are in the excerpts](excerpts/keys.py).

## HubSpot and LinkedIn

**HubSpot** is the connector my prospecting agents were built against, so it is narrow on purpose. It logs each drafted email as scheduled and later marks it sent or failed, keeps a per-contact log so the same piece of content is never sent twice, reads a contact's change history, and manages CRM properties. A contact read returns a fixed list of fields, and naming just the few a job needs is 10 to 15 times cheaper in tokens on batch work. Its tool names and inputs are a locked contract: a change adds an alias and never renames. That narrowness has a cost, so for one-off exploration my agents call HubSpot's own API directly.

**LinkedIn** serves my paid ads. It lists ad accounts and campaigns, reports results by campaign, ad, company or job title, sets up conversion tracking, and sends conversion events from the server, hashing each email on my Mac first. It has no tool that creates, starts or re-budgets a campaign, and its one raw-request tool may touch spend only with my explicit OK.

## What they will never do

- Delete an email or a Drive file for good. Every delete is to the trash.
- Manage who has access to Analytics or Tag Manager. That permission is never requested.
- Publish a Tag Manager change without my say-so. The tool tells the agent to wait for an explicit request.
- Create, start or re-budget a LinkedIn campaign without my explicit OK.
- Start for a session nobody is watching, unless its script opted in.
- Put a key in Git or print one. The 36 commits hold placeholders only.

## Design choices that carry over

- **One codebase, many accounts, each labelled where the model reads it.** The label is in the instructions and on every result, not in a filename the model never sees.
- **Read a secret where it lives, at the moment it is needed.** A copy goes stale; a pointer does not.
- **Decide who is asking before handing out power.** Anything unattended gets nothing by default and has to opt in by name.
- **Assume the config will be rewritten under you.** The desktop app has dropped or reverted entries at least five times since October. Every change also saves a labelled copy, and one command puts a single entry back.
- **Make setup refuse.** A guard against running jobs twice, a check that refuses the wrong key, the same permissions on every computer, and a live call to prove it.
- **The running copy is the record.** The app runs the connectors from my Mac, so a saved edit is live at the next restart. Each change is tested with a real call, written into the changelog and pushed to GitHub in the same sitting.

## How I built it

I am not an engineer by training. I decided what each connector must do and must refuse, and Claude Code wrote the code under that direction. Google began on 9 April 2026 as Gmail and Calendar for one account, and grew over seven months into 68 tools across six accounts. On 19 November 2026 alone, the changelogs record more than a dozen releases: the Terminal bridge and its same-day fix, the second-computer setup, and most of the LinkedIn connector.

Every rule here came from something that went wrong, and [the dated log](docs/rules-from-failures.md) has each one. [The full write-up](docs/how-it-works.md) covers each connector in more depth.

The graphics on this page are drawn by code as well, so they rebuild when the numbers change: [graphics/](graphics/).

## Where it fits

The connectors are the plumbing under the rest of this series. [Ad Shop](https://github.com/ryanjoconnor/ad-shop)'s sessions reach LinkedIn through them, and the [Command Center](https://github.com/ryanjoconnor/command-center) reads Google with the same sign-ins. [Front Desk](https://github.com/ryanjoconnor/front-desk) is the opposite case: it runs unattended and reads mail from strangers, and the gate above is there so that a run like it can never pick these connectors up.
