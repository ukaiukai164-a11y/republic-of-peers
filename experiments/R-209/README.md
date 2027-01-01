# Leave even when delivery is uncertain

This offline experiment lets you withdraw without erasing the last attempt. It uses two fictional tasks and simulated deliveries. Nothing is sent. Use Linux, Python 3.10+ with SQLite and a trusted local directory. Run from this directory with the neighboring R-208 experiment available for comparison.

    python3 -I -B check.py

## Try an interrupted delivery

In Bash, run the following in one session. The second tick deliberately kills its own Python process after printing the simulated send. The shell may print “Killed”. Continue with export and exit, never repeat that tick.

```bash
runner="$PWD/runner.py"
(
  folder=$(mktemp -d) && cd "$folder" || exit 1
  echo '{"scope":"pond-v1","reserve":[6,12,2]}' | python3 -I -B "$runner" join
  echo '{"scope":"pond-v1","epoch":1,"id":"C2","now":1,"at":1,"sample":{"hour":20,"day":21,"week":[1,6]}}' | python3 -I -B "$runner" tick
  echo '{"scope":"pond-v1","epoch":1,"id":"B3","now":2,"at":2,"sample":{"hour":16,"day":17,"week":[2,6]}}' | python3 -I -B "$runner" tick lost || test "$?" = 137 || exit 1
  for action in export exit export exit export; do
    echo '{}' | python3 -I -B "$runner" "$action"
  done
)
```

Read the two fields together. The first export should show participation (`consent`) on and task status (`mode`) unknown. Both later exports should show exit and unknown, epoch 2, claim `pond-v1/1/B3`, progress 1 and the C2 draft “Paper can vanish.” The claim identifies the earlier attempt. Withdrawal cannot recall it or prove delivery. The local file `pond209.db` stays in the temporary folder. R-208’s `pond.db` is separate. Do not restore an older copy to resume work.

## Controls and limits

- Send `{}` to pause, resume, exit or export. Pause requires explicit resume on unfinished, unambiguous work. Exit is final for this database. Unknown and done block further dispatch even with consent on.
- A tick handles at most one task. Only a quota hold can lift on a fresh eligible tick without a new control action. The hourly and daily token balances and the weekly request balance (limit minus used) must remain strictly above the three chosen floors after deducting 4, 4 and 1 respectively.
- The caller supplies fictional integer seconds from 0 to 1,000,000,000 and balances updated for all prior use. Require previous accepted tick time < observation time <= current time and age under 120 seconds. No real clock, provider, background timer or account is connected.
