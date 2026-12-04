# Every rule came from a real case

The connectors grew by being used in real accounts and corrected the moment something went wrong. This is that log, oldest first. Addresses, account ids and the names of private repositories are left out; the dates and the rules are real.

Rules marked **(in code)** are enforced by the program itself. The rest are written into each connector's working rules, which every change has to follow.

---

**13 October 2026. The podcast account's connector vanished.**
It had been added three weeks earlier. The desktop app had rewritten its config from an older copy it was holding in memory, and the entry was simply gone.
*Rule now:* every intended change to an entry also saves a labelled copy of it. To put one back: quit the app, run one command that restores that entry only from its newest copy, reopen **(in code)**.

**13 October. An edit made at 12:08 was gone by 12:13.**
The app was open while the config was edited, and it wrote its own version over the change.
*Rule now:* an edit made while the app is open is not done until the app has restarted and still shows it.

**13 October. The Google connector had no commits for four weeks.**
A stale lock file had stopped every commit since mid-September, and nobody noticed, because the app runs the connector straight from the folder on my Mac.
*Rule now:* every change is tested by starting the connector and making a real call, recorded in the changelog, checked for secrets and pushed to GitHub in the same sitting. No pull request: the folder is the running copy, and a waiting pull request would leave it and GitHub disagreeing.

**13 October. A copied HubSpot key went stale.**
A copy of the HubSpot key had been placed in Claude Code's own list. When the key changed, the copy did not.
*Rule now:* a key is never copied. Anything that needs one reads it where it lives, at the moment it starts **(in code, since 19 November)**.

**15 October. Every "anyone with the link" share failed.**
Drive answered 403 to each one, because the request asked Google to send a notification email, which only makes sense for a person or a group.
*Rule now:* the email settings are sent only for shares to a person or a group **(in code)**.

**15 and 16 October, and 19 November. The work account lost its Analytics sign-in.**
Three times the app reverted that account's entry to an older sign-in without the Analytics permissions, once 18 seconds after the new one was saved.
*Rule now:* the same restore routine. The saved copy is the source of truth, not the live config.

**18 and 19 November. The LinkedIn entry was dropped, and the first restore made it worse.**
The entry was added while the app was open, and the app dropped it. LinkedIn's first restore script checked whether the app was running with a tool that cannot see it from a Claude Code shell, concluded it was not, and wrote the live config anyway.
*Rule now:* the app is detected another way, and if the check cannot tell, the answer is "running". The restore refuses while the app runs **(in code)**.

**19 November. LinkedIn rejected the obvious setting for website conversion tracking.**
*Rule now:* rules that use LinkedIn's website tag leave that field out entirely, which LinkedIn accepts **(in code)**.

**19 November. A server-side conversion rule was refused: "Conversion permissions are needed".**
It had been signed with the regular sign-in.
*Rule now:* those calls are signed with the separate, server-side token **(in code)**.

**19 November. Saving that token read an empty clipboard.**
The script read the token from the clipboard, and clicking the token in LinkedIn's Campaign Manager had not copied it, so the first run failed.
*Rule now:* the token is pasted at a hidden prompt, tidied of what a paste can add, and checked with LinkedIn before it is saved; a refused token is never saved **(in code)**. The tidying is [in the excerpts](../excerpts/keys.py).

**19 November. Terminal sessions had no connectors at all.**
Coding sessions I start from Terminal could not open their own tracker sheet and had to ask a desktop session to type each row for them.
*Rule now:* the Terminal bridge, which gives Terminal every connector the app has without copying a key **(in code)**.

**19 November, the same morning. The bridge's first version doubled every desktop session's servers.**
It put its lines in a list the desktop app's sessions also read, where they replaced the app's shared copies. Each new desktop session started seven or eight servers of its own. The bridge's own log showed it.
*Rule now:* the app's connectors never go in that shared list. Terminal's lines live in a separate file that only an interactive shell hands to Claude **(in code)**.

**19 November, before anything went wrong. Scheduled jobs.**
The scheduled jobs on my Mac run Claude with every permission, and some of them read mail from strangers. Being listed for Terminal must not hand them a way to send mail or write to the CRM.
*Rule now:* a session nobody is watching is refused unless its own script opts in by name **(in code)**. The gate is [in the excerpts](../excerpts/session_gate.py).

**19 November. A second computer, set up by hand, held the main Mac's HubSpot key.**
It also held hand-made copies of all seven entries, keys included, in Claude Code's shared list.
*Rule now:* setup refuses the main Mac's HubSpot key, even when it is already on file, and the Terminal step removes such copies **(in code)**.

**19 November, from LinkedIn's documentation. Asking for a different set of permissions cancels every earlier sign-in.**
A second computer that asked for a different set would have signed the main Mac out.
*Rule now:* both computers ask for exactly the same set, and a check compares what LinkedIn actually granted **(in code)**.

**19 November. The one-line setup command, copied from a picture, arrived mangled.**
*Rule now:* the runbook also gives the same thing as four short commands.

**19 November. The update step was killed when a two-second session ended.**
*Rule now:* the update detaches from the session that starts it **(in code)**.

**19 November. A test scheduled job was refused access to the Desktop folder.**
*Rule now:* updates run when a Claude session starts, not from a scheduled job, so the computer needs no extra disk permission **(in code)**.

**19 November. A failed fetch was reported as "up to date".**
*Rule now:* it says it could not reach GitHub **(in code)**.

**30 November. Moving to a new Mac: a scheduled job's "off" setting does not travel.**
macOS keeps that setting outside the job itself, so a job switched off on the old Mac would arrive switched on.
*Rule now:* switched-off jobs are moved out of the jobs folder before a move.

**1 December. LinkedIn's sign-in opened the wrong LinkedIn account.**
The browser was already signed in to another account.
*Rule now:* sign in from a private window.
