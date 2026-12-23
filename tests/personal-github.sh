#!/bin/sh
# Offline checks for the installed guard. Never connect to GitHub.
set -eu
hooks=$(git rev-parse --path-format=absolute --git-common-dir)/hooks
url=git@github.com:gvishwateja-25/portfolio.git
blocked() {
    if output=$("$@" 2>&1); then echo "Unexpected success: $*" >&2; exit 1; fi
    case "$output" in *"Personal GitHub guard blocked operation:"*) ;; *) echo "$output" >&2; exit 1;; esac
}
"$hooks/pre-push" origin "$url"
blocked "$hooks/pre-push" origin https://github.com/gvishwateja-25/portfolio.git
blocked env GIT_SSH_COMMAND=false "$hooks/pre-push" origin "$url"
blocked "$hooks/personal-ssh" -i office git@github.com "git-receive-pack 'gvishwateja-25/portfolio.git'"
blocked "$hooks/personal-ssh" git@github.com "git-receive-pack 'office/repo.git'"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/personal-ssh"' EXIT
sed 's/SHA256:6ySz/SHA256:AAAA/' "$hooks/personal-ssh" > "$tmp/personal-ssh"
blocked sh "$tmp/personal-ssh" git@github.com "git-receive-pack 'gvishwateja-25/portfolio.git'"
echo "Personal GitHub guard checks passed"
