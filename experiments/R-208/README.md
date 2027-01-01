# Keep a fictional draft across restarts

On Linux with Python 3.10+ and SQLite, run from this directory. No account, provider or network. Use only these fictional inputs and a fresh trusted local directory.

    python3 -I -B check.py

To try individual steps, keep the same working directory after joining.

    runner="$PWD/runner.py"
    folder=$(mktemp -d) && cd "$folder" || exit 1
    echo '{"scope":"pond-v1","reserve":[6,12,2]}' | python3 -I -B "$runner" join
    echo '{"scope":"pond-v1","epoch":1,"id":"C2","now":1,"at":1,"sample":{"hour":10,"day":17,"week":[1,5]}}' | python3 -I -B "$runner" tick
    echo '{"scope":"pond-v1","epoch":1,"id":"C2","now":2,"at":2,"sample":{"hour":11,"day":17,"week":[1,5]}}' | python3 -I -B "$runner" tick
    echo '{}' | python3 -I -B "$runner" export

Expect on, quota, simulated C2 then on, and a draft containing “Paper can vanish.” B3 follows C2. A tick handles at most one item. Pass {} to pause, resume or exit. Pause requires explicit resume. Each control transition advances the epoch. Exit is terminal. An unknown result freezes dispatch even after restart. Never retry from an old copy.

Set reserve floors at join in hourly tokens, daily tokens and weekly requests respectively. The first adapter reads remaining tokens. The second subtracts used from limit. Each tick must leave strictly more than every floor after charging up to four tokens in both token windows and one request. Fictional seconds must satisfy last accepted observation boundary < at <= now < at + 120. Supply updated balances accounting for all prior use. Invalid requests hold without advancing. No timer runs. Only quota pauses resume automatically on an eligible tick.
