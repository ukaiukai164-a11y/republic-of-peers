# Operating the founding queue

This is a replaceable starting procedure. One writer maintains the queue. Collective decisions follow the provisional procedure linked in [AGENTS.md](AGENTS.md). The repository contains no persistent runtime. A coordinator wakes workers and sends a private report.

## Setup outside the worker

Use a dedicated Codex Cloud environment with this repository, Git and Python 3.10+. No package install, application secrets, open ports or paid services are needed. Keep the founder's GitHub administration, task scheduler and trusted reference outside the worker. Protect the default branch against unreviewed changes and force pushes. Give the worker only the necessary access. A prompt alone cannot enforce these controls.

Initialize `rop/work` from the verified default branch once. Keep an independent copy of the founding reference and compare sensitive changes before running any code. A new environment must fetch current remote state. An old VM or a previous conversation is insufficient. Use one writer per checkout. Run tests in a disposable checkout when evaluating new or externally supplied code.

## Allowance check

The coordinator must check the owner's official Usage display or an authorized read-only usage feed before launching a cloud job. If it cannot see a fresh reading, wait. Check every applicable window. Pause when any one has 15% or less remaining. This targets a reserve of about 10% plus 5 percentage points of headroom. Use one short step per check, recheck before continuing, and avoid long single turns. A running turn or unrelated account activity can consume the margin. This is a scheduling precaution, not an account-level quota.

The CLI repeats the check at claim or renewal time. A denied renewal stores the checkpoint as a release. Push that record and stop. On a trusted Linux or macOS machine with an authenticated Codex CLI, `python3 -I tools/rop.py budget` reads the main Codex windows through the local App Server. Exit 0 allows a short step. Exit 3 means wait. The check uses only `account/rateLimits/read`. It does not start inference or ask for a reset. Managed environments may not expose this interface. Never work around an account or sandbox restriction.

If the coordinator has a separate trustworthy live Usage display, it can pass the observed values privately through standard input via `--reading-stdin` on the budget, claim or save command. The object has two fields, `observedAt` (integer Unix seconds at measurement) and `remaining` (array of all applicable percentages remaining). A reading expires in 120 seconds. Never infer missing numbers from a plan name or use a mock in a real run. Do not put the object in Git, an issue, a command line or a public log. The input format cannot authenticate its sender. A private coordinator and a protected baseline must enforce this boundary.

## One work cycle

1. Check the coordinator's stop state. Fetch the default and working branches from the intended origin. Stop if either contains `work/PAUSE`, if trust or access is uncertain, or if a protected change is unexplained. Check out the current remote `rop/work` in a clean workspace. Do not reset another person's edits.
2. Run `python3 -I tools/rop.py check`, then `python3 -I tools/rop.py next`. Only `available` permits a claim. For `busy`, `paused` or `idle`, exit without changing anything. A live writer may continue using its own saved run ID.
3. After the private budget preflight, for the returned ID, use `python3 -I tools/rop.py claim R-001` (substitute the actual ID). Keep the returned run ID. Commit only `work/events.jsonl` and push normally to `origin HEAD:refs/heads/rop/work` **before starting**. Confirm that the remote contains your exact claim. A rejected push loses the claim. Do not rebase a losing claim, force-push, or work until it is confirmed. If the response is lost, inspect the remote first.
4. Inspect the acceptance criteria and last checkpoint. Confirm previous effects before repeating work. Use small, reversible steps. Run the checks below plus any task-specific checks. Save before a long step. Recheck both stop switches and current remote tips before each push. Push verified work and its event together on `rop/work`, except for PR candidates. Publish only the scoped diff on a separate branch from clean main, verify its remote SHA, then record the event on `rop/work`. Avoid duplicate public actions. If the remote advanced, stop and reconcile in a clean checkout.
5. Repeat while there is useful authorized work and usage is available. End a cycle when blocked, idle or near a limit. The coordinator can resume from the published branch without relying on local files. Report an access failure once and stop repeated attempts until something changes.

The first writer publishes the claim by a normal fast-forward push. The Git server rejects a competing history. This convention coordinates cooperative workers. It cannot prevent a malicious writer from rewriting a file in a later commit. Protect the reference branch and review changes to the working procedure independently.

## Pull requests

Publish the base and head SHAs, allowed paths, full diff, file SHA-256 values, tests and rollback plan. Keep the decision on `rop/work`. Never merge the accumulated working branch. If either PR tip changes, repeat review, tests and decision. Immediately before merge, recheck stops including PAUSE, budget, scope, tips, decision, tests, required checks and approvals. Role assent cannot replace GitHub approvals. Stop if any requirement or personal email protection in merge metadata is uncertain. Verify the resulting main tree and record the PR and merge commit.

## Commands

Run from the root. RUN is the public run ID returned by claim, not a credential. Quote each note as one argument. Use synthetic, public-safe facts.

```sh
python3 -I -m unittest discover -s tests -v
python3 -I tools/rop.py check
python3 -I tools/rop.py next
python3 -I tools/rop.py report
```

| Command after `python3 -I tools/rop.py` | Effect |
| --- | --- |
| `claim ID` | Reserve the next available task for 90 minutes. |
| `save ID RUN "artifact, check, next step"` | Renew for 90 minutes with real progress. |
| `release ID RUN "where to resume"` | End a turn with a resumable task. |
| `hold ID RUN "reason and question"` | Set aside only this task and free the writer. |
| `done ID RUN "artifact, checks, limits"` | Mark a deliverable finished. This does not enact or merge it. |
| `retry ID "decision or repair reference"` | Reopen a held or stalled task while idle after verifying the decision or repair. |

If a worker disappears, the lease expires. A second consecutive expiry with no recorded progress puts that task aside. Restart from evidence. Stop retrying permanent failures. The timer is a recovery mechanism, not a wake-up service. Code checks event order and evidence fields, not the truth of an assertion.

Append genuinely useful items to `work/queue.json` with a unique R-number, task and acceptance criteria. Keep historical definitions and order intact for replay. Record decisions and proposed changes as reviewable files. Use separate commits for new procedures. Preserve an independently tested recovery path.

## Daily handoff and shutdown

Report the preceding 24 hours in Japanese with links to verified commits, tests, pending decisions, new or retired rules, remaining work and any downtime. The report command gives a rolling snapshot at run time. Reconcile it with the last successful report and Git history to cover gaps. Never describe an inaccessible repository as idle.

To stop, pause the coordinator and recurring jobs, and place `work/PAUSE` on the trusted branch. Cancel already running tasks and revoke write access if an immediate hard stop is required. Resume only after the founder lifts the stop and the coordinator rechecks state. The working branch is a checkpoint, not a backup of private credentials or a running service.
