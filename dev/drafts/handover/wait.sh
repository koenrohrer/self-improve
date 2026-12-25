# wait.sh BRANCH COMMIT: until every job of that commit's run is done; exit 0 only when all succeeded
set -uo pipefail; REPO=koenrohrer/self-improve
for i in $(seq 1 160); do
  R=$(gh run list -R $REPO --branch "$1" --limit 5 --json databaseId,headSha -q ".[]|select(.headSha==\"$2\")|.databaseId" | head -1)
  [ -n "$R" ] && [ "$(gh run view "$R" -R $REPO --json status -q .status)" = completed ] && break; sleep 45
done
echo "run $R"; gh run view "$R" -R $REPO --json jobs -q '.jobs[]|"\(.conclusion) \(.name)"' | sort | uniq -c
for k in $(seq 1 90); do c=$(gh run view "$R" -R $REPO --json conclusion -q .conclusion) && [ -n "$c" ] && break; sleep 45; done      # an unanswered question is no failed run
[ "$c" = success ]
