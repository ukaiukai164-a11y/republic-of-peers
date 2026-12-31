#!/bin/bash
# Run from repository root. Only local file transport, synthetic history.
set -eu
export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
tmp=$(mktemp -d)
git init -q -b rop/work "$tmp/a"
cp -r tools tests "$tmp/a/"
mkdir "$tmp/a/work"
cp work/queue.json "$tmp/a/work/"
cd "$tmp/a"
commit_fixture() {
  git add .
  GIT_AUTHOR_NAME='RoP Worker' GIT_AUTHOR_EMAIL=worker@rop.invalid GIT_COMMITTER_NAME='RoP Worker' GIT_COMMITTER_EMAIL=worker@rop.invalid git commit --only -qm "$1" -- .
  test "$(git log -1 --format='%an <%ae>|%cn <%ce>')" = 'RoP Worker <worker@rop.invalid>|RoP Worker <worker@rop.invalid>'
}
queue_cli() { python3 -I tools/rop.py "$@"; }
commit_fixture seed
git clone -q --bare . ../hub
git remote add origin "$tmp/hub"
git clone -q ../hub ../b
for writer in a b; do
  cd "$tmp/$writer"
  printf '{"at":"2020-01-01T00:00:00+00:00","id":"R-001","event":"claim","run":"000000000000000%s","note":"fixture"}\n' "$writer" > work/events.jsonl
  queue_cli check
  commit_fixture claim
done
cd ../a
git push origin HEAD:refs/heads/rop/work
winner=$(git rev-parse HEAD)
cd ../b
if git push origin HEAD:refs/heads/rop/work; then exit 1; fi
cd ..
git clone -q hub recovery
cd recovery
test "$(git rev-parse HEAD)" = "$winner"
queue_cli next
queue_cli release R-001 000000000000000a stale && exit 1
queue_cli check
queue_cli report
python3 -I -m unittest discover -s tests
queue_cli next | grep '"state": "available", "id": "R-001"'
printf '{"at":"2020-01-01T02:00:00+00:00","id":"R-001","event":"claim","run":"000000000000000c","note":"replacement"}\n' >> work/events.jsonl
printf '{"at":"2020-01-01T02:01:00+00:00","id":"R-001","event":"release","run":"000000000000000c","note":"resume fixture"}\n' >> work/events.jsonl
queue_cli check
commit_fixture recovered
git push origin HEAD:refs/heads/rop/work
git clone -q ../hub ../verify
cd ../verify
queue_cli next | grep 'resume fixture'
