#!/bin/sh
# Install a trusted copy outside the worktree so branch changes cannot replace it.
set -eu
deny() { echo "Personal GitHub guard blocked operation: $*" >&2; exit 1; }
key=/Users/vishwateja/Documents/personal/key/github_personal_ed25519
fingerprint=SHA256:6ySzXMasiVi4Bbmpj+QTy6V4oTJ5d5gXvNUeBgVOEr8
repo=gvishwateja-25/portfolio.git
host=git@github.com
hooks=$(git rev-parse --path-format=absolute --git-common-dir)/hooks
transport="$hooks/personal-ssh"

verify_key() {
    public=$(/usr/bin/ssh-keygen -y -P '' -f "$key") || deny "cannot read personal key"
    info=$(printf '%s\n' "$public" | /usr/bin/ssh-keygen -E sha256 -lf -) || deny "invalid key"
    case "$info" in
        "256 $fingerprint "*" (ED25519)") ;;
        *) deny "unexpected key fingerprint or type" ;;
    esac
}

case "${0##*/}" in
personal-github.sh)
    [ "${1-}" = install ] || deny "run sh scripts/personal-github.sh install"
    [ "$(git remote get-url --push --all origin)" = "$host:$repo" ] || deny "unexpected origin"
    if git config --get core.hooksPath >/dev/null; then deny "custom hooks path configured"; fi
    verify_key
    mkdir -p "$hooks"
    for file in "$hooks/pre-push" "$transport"; do
        if [ -e "$file" ] || [ -L "$file" ]; then
            cmp -s "$0" "$file" || deny "existing file at $file"
        else
            install -m 755 "$0" "$file"
        fi
    done
    git config --local core.sshCommand "$transport"
    git config --local ssh.variant ssh
    ;;
pre-push)
    [ "${2-}" = "$host:$repo" ] || deny "unexpected push URL"
    [ "${GIT_SSH_COMMAND+x}${GIT_SSH+x}${GIT_SSH_VARIANT+x}" = "" ] || deny "SSH environment override"
    [ "$(git config --get core.sshCommand)" = "$transport" ] || deny "SSH command changed"
    verify_key
    ;;
personal-ssh)
    # Git may request protocol v2 for fetch. Never forward arbitrary SSH options.
    if [ "${1-}" = -o ] && [ "${2-}" = SendEnv=GIT_PROTOCOL ]; then shift 2; fi
    [ "$#" = 2 ] && [ "$1" = "$host" ] || deny "unexpected SSH arguments"
    case "$2" in
        "git-receive-pack '$repo'"|"git-upload-pack '$repo'") ;;
        *) deny "unexpected repository or command" ;;
    esac
    verify_key
    exec /usr/bin/ssh -F /dev/null -o IdentitiesOnly=yes -o IdentityAgent=none \
        -o BatchMode=yes -o PreferredAuthentications=publickey -o PubkeyAcceptedAlgorithms=ssh-ed25519 \
        -o SendEnv=GIT_PROTOCOL -i "$key" "$@"
    ;;
*) deny "unknown invocation" ;;
esac
