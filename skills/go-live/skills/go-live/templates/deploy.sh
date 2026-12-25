#!/usr/bin/env bash
# Puts apps/web/dist on the gh-pages branch, as one new commit on top of the last. Never force-pushes. Build first.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"; dist=apps/web/dist
[ -f "$dist/index.html" ] || { echo "Nothing built yet. Run: npm run build"; exit 1; }
touch "$dist/.nojekyll"
export GIT_INDEX_FILE; GIT_INDEX_FILE="$(git rev-parse --absolute-git-dir)/pages-index"
git read-tree --empty; git --work-tree="$dist" add -A -f .; tree=$(git write-tree); say="Site from $(git rev-parse --short HEAD)"
if git fetch -q origin gh-pages 2>/dev/null; then
  parent=$(git rev-parse FETCH_HEAD)
  [ "$(git rev-parse "$parent^{tree}")" != "$tree" ] || { echo "Already live, nothing to do"; exit 0; }
  commit=$(git commit-tree "$tree" -p "$parent" -m "$say")
else
  commit=$(git commit-tree "$tree" -m "$say")
fi
git push origin "$commit:refs/heads/gh-pages"
