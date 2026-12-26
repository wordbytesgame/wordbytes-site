#!/bin/bash
# Checks the live site: what the app's links need, then the pages. Run it after a push or a DNS change.
set -u
site=https://wordbytes.games
failed=0

# check <what it is> <what came> <what should come>
check() {
  if [[ "$2" == $3 ]]; then echo "ok      $1"; else echo "FAILED  $1: got '$2'"; failed=1; fi
}
status() { curl -s --max-time 7 -o /dev/null -w '%{http_code}' "$1"; }

file=.well-known/apple-app-site-association
check "Apple's file answers itself, with no redirect" "$(status $site/$file)" 200
here=$(cd "$(dirname "$0")/.." && shasum -a 256 < $file)
check "Apple's file is this one" "$(curl -s --max-time 7 $site/$file | shasum -a 256)" "$here"
check "Apple's servers have it (up to a day after a change)" \
  "$(curl -s --max-time 7 https://app-site-association.cdn-apple.com/a/v1/wordbytes.games | grep -c wordbytes)" '[1-9]*'
check "the home page" "$(status $site/)" 200
check "the challenge page answers itself, with no redirect" "$(status $site/link-up)" 200
check "the preview picture" "$(status $site/preview.png)" 200
check "a page that isn't there" "$(status $site/not-there)" 404
check "http goes to https" "$(curl -s --max-time 7 -o /dev/null -w '%{redirect_url}' http://wordbytes.games/)" "$site/"
exit $failed
