#!/bin/bash
: '
claude_session.sh: sync Claude sessions + the repo between the Mac and a GPU instance. Run ON THE MAC.

bash claude_session.sh --download --host <alias>
  - GPU -> Mac: sessions (GPU copy wins, old Mac copy backed up) + git fetch && git reset --hard origin/main.
  - Run before stopping or deleting the GPU; the last line says SAFE TO STOP.

bash claude_session.sh --download --host <alias> --push-gpu "<commit message>"
  - Same, but first pushes the GPU work to GitHub (git_push.sh --with-hub on the GPU).

bash claude_session.sh --upload --host <alias>
  - Mac -> GPU: clones the repo if missing, copies .env, git_push.sh and the sessions.
  - Run on a fresh GPU.

bash claude_session.sh --verify-repo
  - No SSH: lists what differs between this Mac repo and GitHub.

bash claude_session.sh --relocate <old_repo_path>
  - The repo moved on the Mac: re-links its sessions to the new path.

Options: --dry-run (change nothing)  --no-force (keep the destination when copies differ)  --no-repo
<alias> = a Host in ~/.ssh/config (its IP and port change with every new instance).
'

set -euo pipefail

# === Configurable ===
SSH_HOST="vast_RTXpro6000_96GB"        # override per-run with --host <alias>
MAC_REPO="/Users/kapilwanaskar/Downloads/research_projects/cita_ecliptica"   # SwiPO copy (owner Sun Nov 29 2026: move all three chats to the netcup devbox)
GPU_REPO="/workspace/cita_ecliptica"
GIT_BRANCH="main"

# Gitignored ON PURPOSE and rebuilt on the GPU (setup scripts, Hub downloads, the step-2 queue), not git.
# --verify-repo reports these separately so their absence never reads as a failed download.
HF_BACKED=(".venv" ".venv-vantage" "external" "logs"
           "papers/p01-spatial-vqa/eval/data" "papers/p01-spatial-vqa/eval/outputs"
           "papers/p01-spatial-vqa/train/data" "papers/p01-spatial-vqa/train/outputs")

# === Args ===
MODE=""
DRY_RUN=0
FORCE=1   # the source copy wins by default; the overwritten copy is always backed up
DO_REPO=1
FORCE_REPO=0
DEEP=0
OLD_REPO=""
KEEP_LOCAL=0
PUSH_GPU_MSG=""

usage() {
    echo "Usage: bash claude_session.sh --download|--upload|--verify-repo|--import-legacy|--relocate <old_path> [options]"
    echo "  options: --host <alias>  --dry-run  --no-force  --push-gpu <msg>  --no-repo  --deep"
    echo "  e.g. bash claude_session.sh --download --host vast_1x_12gb"
}

while [ $# -gt 0 ]; do
    case "$1" in
        --upload|--download|--import-legacy|--verify-repo) MODE="$1" ;;
        --relocate)
            shift
            [ $# -gt 0 ] || { echo "Error: --relocate requires the OLD absolute repo path"; usage; exit 1; }
            MODE="--relocate"; OLD_REPO="$1" ;;
        --dry-run)    DRY_RUN=1 ;;
        --force)      FORCE=1 ;;
        --no-force)   FORCE=0 ;;
        --no-repo)    DO_REPO=0 ;;
        --force-repo) FORCE_REPO=1 ;;
        --keep-local) KEEP_LOCAL=1 ;;
        --push-gpu)
            shift
            [ $# -gt 0 ] || { echo "Error: --push-gpu requires a commit message"; usage; exit 1; }
            PUSH_GPU_MSG="$1" ;;
        --deep)       DEEP=1 ;;
        --host)
            shift
            [ $# -gt 0 ] || { echo "Error: --host requires an SSH alias (from ~/.ssh/config)"; usage; exit 1; }
            SSH_HOST="$1" ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown arg: $1"; usage; exit 1 ;;
    esac
    shift
done

[ -n "$MODE" ] || { echo "Error: a mode is required"; usage; exit 1; }

# === SSH (quiet: the instance's login banner otherwise prints on every call) ===
SSH_Q=(-o LogLevel=ERROR)
sshq() { ssh "${SSH_Q[@]}" "$@"; }

# === Derived ===
# Claude Code's slug rule: every non-alphanumeric character becomes "-".
slug() { printf '%s' "$1" | sed 's#[^A-Za-z0-9]#-#g'; }

MAC_SLUG="$(slug "$MAC_REPO")"
GPU_SLUG="$(slug "$GPU_REPO")"

MAC_SESSIONS="$HOME/.claude/projects/$MAC_SLUG"   # the LIVE dir claude --resume reads
GPU_SESSIONS_REL=".claude/projects/$GPU_SLUG"     # relative to the GPU's home dir

BACKUP_ROOT="$HOME/.claude_session_backups"
MIRROR="$BACKUP_ROOT/mirror/$GPU_SLUG"            # raw GPU tree, kept for rsync deltas
STAGE="$BACKUP_ROOT/.stage"                       # transient, path-rewritten tree

# Where the previous version of this script parked its backups. Its MAC_BASE
# pointed at a stale clone under Downloads, not at the live repo — which is
# also why it was shipping a two-month-old .env to the GPU.
LEGACY_BASE="/Users/kapilwanaskar/Downloads/research_projects/factorjepa_stale_jun24"
LEGACY_DIR="$LEGACY_BASE/.claude_sessions/projects/$GPU_SLUG"
MAC_ENV="$MAC_REPO/.env"
MAC_GITPUSH="$MAC_REPO/git_push.sh"

if [ "$(uname)" != "Darwin" ]; then
    echo "Warning: this script is meant to run on the Mac, not on $(uname). Continuing anyway."
fi

# =============================================================================
# Session helpers
# =============================================================================

fsize() { wc -c < "$1" | tr -d ' '; }

# canon <file> — emit the file with BOTH machines' repo paths collapsed to one
# neutral token. All merge comparisons happen in this space, so a path rewrite
# (or a transcript that literally mentions the other machine's path) can never
# masquerade as divergence.
canon() {
    CN_A="$MAC_REPO" CN_B="$GPU_REPO" LC_ALL=C perl -pe '
        s!\Q$ENV{CN_A}\E!\x01REPO\x01!g;
        s!\Q$ENV{CN_B}\E!\x01REPO\x01!g;
    ' < "$1"
}

canon_size() { canon "$1" | wc -c | tr -d ' '; }

canon_equal() { cmp -s <(canon "$1") <(canon "$2"); }

# canon_prefix <src> <dst> — true if canon(dst) is a prefix of canon(src).
# head -c closes the pipe early so perl takes SIGPIPE; pipefail is disabled
# inside the subshell to stop that from reading as a comparison failure.
canon_prefix() {
    local cs
    cs=$(canon_size "$2")
    if [ "$cs" -eq 0 ]; then return 0; fi
    ( set +o pipefail
      canon "$1" | head -c "$cs" | cmp -s - <(canon "$2") )
}

# rewrite_tree <src_dir> <stage_dir> <from_path> <to_path>
rewrite_tree() {
    local src="$1" stage="$2"
    export RW_FROM="$3" RW_TO="$4"

    rm -rf "$stage"; mkdir -p "$stage"
    ( cd "$src" && find . -type d ) | while IFS= read -r rd; do mkdir -p "$stage/$rd"; done
    ( cd "$src" && find . -type f ) | while IFS= read -r rf; do
        case "$rf" in
            *.jsonl|*.json|*.md|*.txt|*.js|*.log)
                LC_ALL=C perl -pe 's!\Q$ENV{RW_FROM}\E!$ENV{RW_TO}!g' < "$src/$rf" > "$stage/$rf" ;;
            *)
                cp -p "$src/$rf" "$stage/$rf" ;;
        esac
    done
}

# backup_file <dst_root> <relpath> — stash the version about to be overwritten
backup_file() {
    local root="$1" rel="$2"
    local bdir="$BACKUP_ROOT/$(basename "$root")/$(dirname "$rel")"
    mkdir -p "$bdir"
    cp -p "$root/$rel" "$bdir/$(basename "$rel")"
}

# diverge_report <src> <dst> — compare line by line in canonical space and print where the two copies part:
# lines they share, lines only the source has, lines only the destination has, and the "type" of each
# destination-only line. Sets DST_ONLY_META=1 when every destination-only line is metadata (a session title,
# a summary, a tag), i.e. no message was written on this machine, so taking the source loses nothing.
META_TYPES="summary custom-title ai-title last-prompt tag agent-name"
DST_ONLY_META=0
diverge_report() {
    local out
    out=$(CN_A="$MAC_REPO" CN_B="$GPU_REPO" META="$META_TYPES" LC_ALL=C perl -e '
        sub c { my $x = shift; $x =~ s!\Q$ENV{CN_A}\E!\x01R\x01!g; $x =~ s!\Q$ENV{CN_B}\E!\x01R\x01!g; $x }
        open(my $a, "<", $ARGV[0]) or die; open(my $b, "<", $ARGV[1]) or die;
        my ($n, $la, $lb) = (0);
        while (1) { $la = <$a>; $lb = <$b>; last unless defined $la && defined $lb; last if c($la) ne c($lb); $n++; }
        my ($na, $nb) = (defined $la ? 1 : 0, 0); $na++ while <$a>;
        my %t; my $meta = 1; my %m = map { $_ => 1 } split / /, $ENV{META};
        my @rest = defined $lb ? ($lb) : (); push @rest, $_ while <$b>; $nb = scalar @rest;
        for (@rest) { my ($ty) = /"type"\s*:\s*"([^"]+)"/; $ty //= "?"; $t{$ty}++; $meta = 0 unless $m{$ty}; }
        my ($ta) = defined $la ? $la =~ /"timestamp"\s*:\s*"([^"]+)"/ : ();
        my ($tb) = @rest ? $rest[0] =~ /"timestamp"\s*:\s*"([^"]+)"/ : ();
        printf "        same first %d lines; then the GPU copy has %d more (from %s), this copy has %d more (from %s): %s\n",
            $n, $na, $ta // "?", $nb, $tb // "?", join(", ", map { "$t{$_} $_" } sort keys %t) || "none";
        print(($nb > 0 && $meta) ? "META\n" : "REAL\n");
    ' "$1" "$2")
    printf '%s\n' "$out" | sed -n '1p'
    if [ "$(printf '%s\n' "$out" | sed -n '2p')" = "META" ]; then DST_ONLY_META=1; else DST_ONLY_META=0; fi
}

# merge_tree <src_dir> <dst_dir> — fast-forward-only. Sets DIVERGED.
DIVERGED=0
merge_tree() {
    local src="$1" dst="$2"
    local n_new=0 n_same=0 n_ff=0 n_div=0
    DIVERGED=0

    if [ "$DRY_RUN" -eq 0 ]; then mkdir -p "$dst"; fi
    ( cd "$src" && find . -type d ) | while IFS= read -r rd; do
        if [ "$DRY_RUN" -eq 0 ]; then mkdir -p "$dst/$rd"; fi
    done

    while IFS= read -r rel; do
        rel="${rel#./}"
        local s="$src/$rel" d="$dst/$rel" ss ds
        ss=$(fsize "$s")

        if [ ! -e "$d" ]; then
            printf '    new            %s  (%s B)\n' "$rel" "$ss"
            if [ "$DRY_RUN" -eq 0 ]; then cp -p "$s" "$d"; fi
            n_new=$((n_new + 1)); continue
        fi

        ds=$(fsize "$d")

        # Fast path: byte-identical needs no canonicalisation at all.
        if [ "$ss" -eq "$ds" ] && cmp -s "$s" "$d"; then
            n_same=$((n_same + 1)); continue
        fi

        if canon_equal "$s" "$d"; then
            n_same=$((n_same + 1)); continue
        fi

        if canon_prefix "$s" "$d"; then
            printf '    fast-forward   %s  (+%s B)\n' "$rel" "$((ss - ds))"
            if [ "$DRY_RUN" -eq 0 ]; then backup_file "$dst" "$rel"; cp -p "$s" "$d"; fi
            n_ff=$((n_ff + 1)); continue
        fi

        if [ "$FORCE" -eq 1 ]; then
            printf '    FORCED         %s  (src %s B, dst %s B) — dst overwritten, old copy backed up\n' "$rel" "$ss" "$ds"
            if [ "$DRY_RUN" -eq 0 ]; then backup_file "$dst" "$rel"; cp -p "$s" "$d"; fi
            n_ff=$((n_ff + 1)); continue
        fi

        case "$rel" in
            *.jsonl)
                diverge_report "$s" "$d"
                if [ "$DST_ONLY_META" -eq 1 ]; then
                    printf '    fast-forward   %s  (this copy only added metadata lines; old copy backed up)\n' "$rel"
                    if [ "$DRY_RUN" -eq 0 ]; then backup_file "$dst" "$rel"; cp -p "$s" "$d"; fi
                    n_ff=$((n_ff + 1)); continue
                fi ;;
        esac
        printf '    DIVERGED       %s  (src %s B, dst %s B) — destination KEPT, nothing written\n' "$rel" "$ss" "$ds"
        n_div=$((n_div + 1))
    done < <( cd "$src" && find . -type f )

    echo "    ---- $n_new new, $n_ff fast-forwarded, $n_same unchanged, $n_div diverged"
    DIVERGED=$n_div
}

# sweep_stale_skills: a skill or agent folder that git no longer tracks (renamed or deleted upstream, e.g. md-tables ->
# tables-md on 2026-10-12) keeps only ignored leftovers (__pycache__) after a reset. Move it to .claude/skills/legacy/,
# never delete it. A folder with new, untracked work (a skill not pushed yet) is left alone.
sweep_stale_skills() {
    local root="$1" d rel n
    for d in "$root"/.claude/skills/*/ "$root"/.claude/agents/*/; do
        [ -d "$d" ] || continue
        rel="${d#$root/}"; n=$(basename "$d")
        [ "$n" = "legacy" ] && continue
        [ -z "$(git -C "$root" ls-files -- "$rel")" ] || continue                           # still tracked: a live skill
        [ -z "$(git -C "$root" ls-files --others --exclude-standard -- "$rel")" ] || continue # new work not pushed yet
        if [ "$DRY_RUN" -eq 1 ]; then echo "    would move stale $rel -> .claude/skills/legacy/"; continue; fi
        mkdir -p "$root/.claude/skills/legacy"
        mv "$d" "$root/.claude/skills/legacy/${n}_$(date +%Y%m%d)" && echo "    moved stale $rel -> .claude/skills/legacy/${n}_$(date +%Y%m%d)"
    done
}

fetch_sessions() {
    sshq "$SSH_HOST" "test -d \$HOME/$GPU_SESSIONS_REL" \
        || { echo "FATAL: GPU has no sessions at ~/$GPU_SESSIONS_REL"; exit 1; }

    mkdir -p "$MIRROR"
    if sshq "$SSH_HOST" "command -v rsync >/dev/null 2>&1"; then
        rsync -az --partial -e "ssh -o LogLevel=ERROR" "$SSH_HOST:$GPU_SESSIONS_REL/" "$MIRROR/"
    else
        echo "    (rsync not on GPU — falling back to scp, full transfer)"
        scp -q -o LogLevel=ERROR -C -r "$SSH_HOST:$GPU_SESSIONS_REL/." "$MIRROR/"
    fi
}

# =============================================================================
# Repo helpers
#
# Every "git ... | head -N" is written as "| sed -n '1,Np'" on purpose: head
# closes the pipe early, git dies of SIGPIPE, and under pipefail+errexit that
# aborts the script. sed reads its input to completion, so it cannot.
# =============================================================================

REPO_DIRTY=0
REPO_BEHIND=0

# count_lines <captured-output> — "grep -c ." cannot be used here: on empty
# input it prints 0 AND exits 1, so a "|| printf 0" fallback fires as well and
# yields the two-line string "0\n0", which then crashes every [ -gt ] test.
count_lines() {
    if [ -z "$1" ]; then printf '0'; else printf '%s\n' "$1" | wc -l | tr -d ' '; fi
}

verify_repo() {
    cd "$MAC_REPO"
    REPO_DIRTY=0
    REPO_BEHIND=0

    echo "  --- remote reachability ---"
    local remote_sha local_sha
    remote_sha=$(git ls-remote origin "refs/heads/$GIT_BRANCH" | cut -f1)
    if [ -z "$remote_sha" ]; then
        echo "    FATAL: origin/$GIT_BRANCH not readable — check network or credentials"
        exit 5
    fi
    if git rev-parse --verify --quiet "origin/$GIT_BRANCH" >/dev/null; then
        local_sha=$(git rev-parse "origin/$GIT_BRANCH")
    else
        local_sha="(never fetched)"
    fi
    echo "    github  origin/$GIT_BRANCH : $remote_sha"
    echo "    local   origin/$GIT_BRANCH : $local_sha"
    if [ "$remote_sha" != "$local_sha" ]; then
        if [ "${FETCHED:-0}" -eq 1 ]; then
            echo "    STALE: a fetch ran but did not land (cause (c)); retry, or: git config http.version HTTP/1.1"
        else
            echo "    OLDER: this machine has not fetched since $local_sha; --download fetches before comparing."
        fi
        REPO_BEHIND=1
    fi

    if [ "$local_sha" = "(never fetched)" ]; then
        echo "    -> nothing else can be compared until: git fetch origin"
        return 0
    fi

    echo "  --- commits ---"
    local counts ahead behind
    counts=$(git rev-list --left-right --count "HEAD...origin/$GIT_BRANCH")
    ahead=$(printf '%s' "$counts" | awk '{print $1}')
    behind=$(printf '%s' "$counts" | awk '{print $2}')
    echo "    local-only commits: $ahead   origin-only commits: $behind"
    if [ "$behind" -gt 0 ]; then REPO_BEHIND=1; fi

    echo "  --- tracked files differing from origin/$GIT_BRANCH ---"
    local difflist ndiff
    difflist=$(git diff --name-status "origin/$GIT_BRANCH")
    ndiff=$(count_lines "$difflist")
    echo "    $ndiff file(s)"
    if [ "$ndiff" -gt 0 ]; then
        REPO_DIRTY=1
        printf '%s\n' "$difflist" | sed -n '1,15p' | sed 's/^/      /'
        if [ "$ndiff" -gt 15 ]; then echo "      ... and $((ndiff - 15)) more"; fi
    fi

    echo "  --- files origin/$GIT_BRANCH has but disk does not ---"
    local misslist nmiss
    misslist=$(git diff --diff-filter=D --name-only "origin/$GIT_BRANCH")
    nmiss=$(count_lines "$misslist")
    echo "    $nmiss file(s)"
    if [ "$nmiss" -gt 0 ]; then printf '%s\n' "$misslist" | sed -n '1,10p' | sed 's/^/      /'; fi

    echo "  --- untracked and NOT ignored (git clean -fd would delete these) ---"
    local untlist nunt
    untlist=$(git ls-files --others --exclude-standard)
    nunt=$(count_lines "$untlist")
    echo "    $nunt file(s)"
    if [ "$nunt" -gt 0 ]; then printf '%s\n' "$untlist" | sed -n '1,10p' | sed 's/^/      /'; fi

    echo "  --- absent BY DESIGN (gitignored; restore from HuggingFace, not git) ---"
    local p n
    for p in "${HF_BACKED[@]}"; do
        n=$(count_lines "$(git ls-files "$p")")
        if [ -e "$p" ]; then
            printf '    %-16s on disk %-8s  tracked-in-git %s\n' "$p" "$(du -sh "$p" | cut -f1)" "$n"
        else
            printf '    %-16s ABSENT           tracked-in-git %s\n' "$p" "$n"
        fi
    done
    echo "    -> git will never deliver these; they are rebuilt on the GPU (setup scripts, Hub downloads, the step-2 queue)."

    if [ "$DEEP" -eq 1 ]; then
        echo "  --- deep object check (git fsck --connectivity-only) ---"
        if git fsck --connectivity-only --no-dangling; then
            echo "    OK: every object reachable from origin/$GIT_BRANCH is present"
        else
            echo "    FATAL: object graph is incomplete or corrupt — reclone required"
            exit 5
        fi
    fi

    echo "  --- verdict ---"
    if [ "$REPO_DIRTY" -eq 0 ] && [ "$REPO_BEHIND" -eq 0 ]; then
        echo "    IN SYNC: every tracked file matches origin/$GIT_BRANCH."
    else
        echo "    OUT OF SYNC: see above."
    fi
}

# gpu_repo_state — is every commit and edit on the GPU already on GitHub? Sets GPU_HEAD, GPU_DIRTY, GPU_AHEAD.
GPU_HEAD=""; GPU_DIRTY=0; GPU_AHEAD=0
gpu_repo_state() {
    local st
    st=$(sshq "$SSH_HOST" "cd $GPU_REPO 2>/dev/null && git rev-parse HEAD && git status --porcelain | wc -l && (git rev-list --count @{u}..HEAD 2>/dev/null || echo 0)") \
        || { echo "    (GPU repo not readable at $GPU_REPO)"; return 0; }
    GPU_HEAD=$(printf '%s\n' "$st" | sed -n '1p')
    GPU_DIRTY=$(printf '%s\n' "$st" | sed -n '2p' | tr -d ' ')
    GPU_AHEAD=$(printf '%s\n' "$st" | sed -n '3p' | tr -d ' ')
    echo "    GPU HEAD $GPU_HEAD: $GPU_DIRTY uncommitted path(s), $GPU_AHEAD commit(s) ahead of its origin/$GIT_BRANCH"
}

# sync_repo — reliable replacement for "git fetch && git reset --hard origin/main"
sync_repo() {
    cd "$MAC_REPO"

    echo "  [a] fetch (retried — the pack is multi-GB over HTTPS)"
    local ok=0 attempt
    for attempt in 1 2 3; do
        if [ "$DRY_RUN" -eq 1 ]; then ok=1; break; fi
        if git fetch origin --prune --tags --force; then ok=1; break; fi
        echo "      attempt $attempt failed — retrying in 3s"
        sleep 3
    done
    if [ "$ok" -eq 0 ]; then
        echo "      FATAL: fetch failed 3 times."
        echo "             Try: git config http.version HTTP/1.1   (HTTP/2 stream resets)"
        return 1
    fi

    echo "  [b] assert the fetch actually landed"
    local remote_sha local_sha
    remote_sha=$(git ls-remote origin "refs/heads/$GIT_BRANCH" | cut -f1)
    local_sha=$(git rev-parse "origin/$GIT_BRANCH")
    if [ "$remote_sha" != "$local_sha" ] && [ "$DRY_RUN" -eq 0 ]; then
        echo "      FATAL: origin/$GIT_BRANCH is $local_sha but GitHub says $remote_sha"
        return 1
    fi
    echo "      origin/$GIT_BRANCH = $local_sha"

    FETCHED=1
    verify_repo
    if [ "$REPO_DIRTY" -eq 1 ]; then
        if [ "$KEEP_LOCAL" -eq 1 ]; then
            echo "      SKIPPED (--keep-local): the Mac has local edits; nothing reset."
            return 1
        elif [ "$FORCE_REPO" -eq 1 ]; then
            echo "      --force-repo: local edits will be discarded (no stash)."
        else
            local ts bdir
            ts=$(date +%Y%m%d-%H%M%S); bdir="$BACKUP_ROOT/repo"
            echo "  [b2] stash local edits (nothing is lost; restore with: git stash pop)"
            if [ "$DRY_RUN" -eq 0 ]; then
                mkdir -p "$bdir"
                git diff HEAD > "$bdir/$ts.patch"
                git ls-files --others --exclude-standard > "$bdir/$ts.untracked.txt"
                git stash push --include-untracked -m "claude_session auto-stash $ts" | sed 's/^/      /'
                echo "      patch copy: $bdir/$ts.patch  (untracked list: $ts.untracked.txt)"
            fi
        fi
    fi

    echo "  [c] reset working tree to origin/$GIT_BRANCH"
    if [ "$DRY_RUN" -eq 0 ]; then git reset --hard "origin/$GIT_BRANCH"; fi

    # -fd, deliberately NOT -fdx. Without -x, gitignored paths survive, so
    # .env, venv_walkindia/, data/, outputs/ and deps/ are left untouched.
    echo "  [d] remove untracked, non-ignored leftovers (git clean -fd)"
    if [ "$DRY_RUN" -eq 1 ]; then
        git clean -nd | sed 's/^/      would /'
    else
        git clean -fd | sed 's/^/      /'
    fi

    sweep_stale_skills "$MAC_REPO"

    echo "  [e] post-condition"
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "      (dry run — not checked)"
    elif [ -z "$(git status --porcelain)" ] && git diff --quiet "origin/$GIT_BRANCH"; then
        echo "      VERIFIED: working tree is byte-identical to origin/$GIT_BRANCH"
    else
        echo "      FATAL: tree still differs from origin/$GIT_BRANCH — run --verify-repo"
        return 1
    fi
}

# =============================================================================
# Modes
# =============================================================================
case "$MODE" in

    --download)
        echo "=== Download: GPU ($SSH_HOST) -> Mac ==="
        echo "    $GPU_REPO  ->  $MAC_REPO"
        echo

        echo "[0/4] GPU repo: is its work on GitHub?"
        if [ -n "$PUSH_GPU_MSG" ] && [ "$DRY_RUN" -eq 0 ]; then
            echo "    pushing from the GPU: git_push.sh --with-hub --account kapil \"$PUSH_GPU_MSG\""
            printf '%s\n' "$PUSH_GPU_MSG" | sshq "$SSH_HOST" "cd $GPU_REPO && IFS= read -r MSG && bash git_push.sh --with-hub --account kapil \"\$MSG\"" \
                | sed -n -E '/pushed|Done|FATAL|nothing to commit/p' | sed 's/^/    /' || echo "    FATAL: push from the GPU failed"
        fi
        gpu_repo_state

        # Sessions first: they are irreplaceable and the instance may be about
        # to be destroyed. A repo problem must never cost you the transcripts.
        echo "[1/4] fetch  ~/$GPU_SESSIONS_REL  ->  mirror"
        fetch_sessions

        echo "[2/4] rewrite  $GPU_REPO  ->  $MAC_REPO"
        rewrite_tree "$MIRROR" "$STAGE" "$GPU_REPO" "$MAC_REPO"

        echo "[3/4] merge into $MAC_SESSIONS"
        merge_tree "$STAGE" "$MAC_SESSIONS"
        rm -rf "$STAGE"
        SESSION_DIVERGED=$DIVERGED

        REPO_RC=0
        if [ "$DO_REPO" -eq 0 ]; then
            echo "[4/4] repo sync SKIPPED (--no-repo)"
        else
            echo "[4/4] repo: git fetch && git reset --hard origin/$GIT_BRANCH  (Mac edits are discarded)"
            if [ "$DRY_RUN" -eq 0 ]; then
                ( cd "$MAC_REPO" && git fetch origin && git reset --hard "origin/$GIT_BRANCH" ) || REPO_RC=1
            fi
            sweep_stale_skills "$MAC_REPO"
        fi

        # Is the GPU's work on GitHub? Its HEAD must be an ancestor of (or equal to) the fetched origin/main.
        GPU_SAFE=1
        if [ -n "$GPU_HEAD" ]; then
            if [ "$GPU_DIRTY" != "0" ]; then GPU_SAFE=0; fi
            if ! ( cd "$MAC_REPO" && git merge-base --is-ancestor "$GPU_HEAD" "origin/$GIT_BRANCH" 2>/dev/null ); then GPU_SAFE=0; fi
        fi

        echo
        if [ "$SESSION_DIVERGED" -gt 0 ]; then
            echo "WARNING: $SESSION_DIVERGED session file(s) diverged — both machines appended since the last sync."
            echo "         Nothing was overwritten. Inspect, then re-run with --force to take the GPU copy."
            exit 3
        fi
        echo "Sessions OK. On the Mac:  cd $MAC_REPO && claude --resume"
        if [ "$GPU_SAFE" -eq 0 ]; then
            echo "NOT SAFE TO STOP THE GPU: it holds $GPU_DIRTY uncommitted path(s) and/or commits GitHub does not have."
            echo "         Re-run with:  --push-gpu \"<commit message>\""
            exit 6
        fi
        if [ "$REPO_RC" -ne 0 ]; then
            echo "Repo NOT synced — see [4/4] above."
            exit 4
        fi
        echo "SAFE TO STOP THE GPU: sessions synced, GPU work is on GitHub, this Mac matches origin/$GIT_BRANCH."
        ;;

    --upload)
        echo "=== Upload: Mac -> GPU ($SSH_HOST) ==="
        echo "    $MAC_REPO  ->  $GPU_REPO"
        echo

        [ -f "$MAC_ENV" ]      || { echo "FATAL: $MAC_ENV missing on Mac"; exit 1; }
        [ -f "$MAC_GITPUSH" ]  || { echo "FATAL: $MAC_GITPUSH missing on Mac"; exit 1; }
        [ -d "$MAC_SESSIONS" ] || { echo "FATAL: no Mac sessions at $MAC_SESSIONS"; exit 1; }

        if ! sshq "$SSH_HOST" "test -d $GPU_REPO/.git"; then
            sshq "$SSH_HOST" "test -e $GPU_REPO" && { echo "FATAL: $GPU_REPO exists on the GPU but is not a git repo"; exit 1; }
            REPO_URL=$(cd "$MAC_REPO" && git remote get-url origin | sed -E 's#https://[^@/]*@#https://#')
            echo "[0/4] clone $REPO_URL -> $GPU_REPO on the GPU"
            TOKEN=$(sed -n 's/^[[:space:]]*\(export[[:space:]]*\)\{0,1\}GITHUB_TOKEN_KAPIL=//p' "$MAC_ENV" | sed -n '1p' | tr -d "\"' \r")
            [ -n "$TOKEN" ] || { echo "FATAL: GITHUB_TOKEN_KAPIL not in $MAC_ENV (needed to clone the private repo)"; exit 1; }
            if [ "$DRY_RUN" -eq 0 ]; then
                # the token travels on ssh stdin only: never on a command line, never stored in the clone's config
                printf '%s' "$(printf 'kapilw25:%s' "$TOKEN" | base64 | tr -d '\n')" | sshq "$SSH_HOST" \
                    "IFS= read -r A; git -c credential.helper= -c \"http.extraheader=AUTHORIZATION: basic \$A\" clone --branch $GIT_BRANCH $REPO_URL $GPU_REPO" \
                    || { echo "FATAL: clone failed"; exit 1; }
                sshq "$SSH_HOST" "git -C $GPU_REPO log --oneline -1" | sed 's/^/    cloned at /'
            fi
            unset TOKEN
        fi

        echo "[1/4] .env -> $GPU_REPO/.env"
        if [ "$DRY_RUN" -eq 0 ]; then scp -q -o LogLevel=ERROR "$MAC_ENV" "$SSH_HOST:$GPU_REPO/.env"; fi

        echo "[2/4] git_push.sh -> $GPU_REPO/git_push.sh"
        if [ "$DRY_RUN" -eq 0 ]; then
            scp -q -o LogLevel=ERROR "$MAC_GITPUSH" "$SSH_HOST:$GPU_REPO/git_push.sh"
            sshq "$SSH_HOST" "chmod +x $GPU_REPO/git_push.sh"
        fi

        # Pull the GPU's current state first so the fast-forward check runs
        # locally against real bytes — the GPU never runs any merge logic.
        echo "[3/4] check GPU state (mirror refresh)"
        mkdir -p "$MIRROR"
        if sshq "$SSH_HOST" "test -d \$HOME/$GPU_SESSIONS_REL"; then
            fetch_sessions
            rewrite_tree "$MAC_SESSIONS" "$STAGE" "$MAC_REPO" "$GPU_REPO"
            merge_tree "$STAGE" "$MIRROR"
            if [ "$DIVERGED" -gt 0 ]; then
                rm -rf "$STAGE"
                echo
                echo "ABORTED: $DIVERGED file(s) on the GPU are ahead of, or diverged from, the Mac."
                echo "         Run:  bash claude_session.sh --download --host $SSH_HOST"
                echo "         first, then upload. (--force overrides.)"
                exit 3
            fi
        else
            echo "    GPU has no sessions yet — first upload to this instance."
            rewrite_tree "$MAC_SESSIONS" "$STAGE" "$MAC_REPO" "$GPU_REPO"
            if [ "$DRY_RUN" -eq 0 ]; then
                rm -rf "$MIRROR"; mkdir -p "$MIRROR"; cp -R "$STAGE/." "$MIRROR/"
            fi
        fi
        rm -rf "$STAGE"

        echo "[4/4] push mirror -> ~/$GPU_SESSIONS_REL"
        if [ "$DRY_RUN" -eq 0 ]; then
            sshq "$SSH_HOST" "mkdir -p \$HOME/$GPU_SESSIONS_REL"
            if sshq "$SSH_HOST" "command -v rsync >/dev/null 2>&1"; then
                rsync -az --partial -e "ssh -o LogLevel=ERROR" "$MIRROR/" "$SSH_HOST:$GPU_SESSIONS_REL/"
            else
                scp -q -o LogLevel=ERROR -C -r "$MIRROR/." "$SSH_HOST:$GPU_SESSIONS_REL/"
            fi
        fi

        echo
        # A fresh Vast box has no Claude Code, and ~/.local/bin is not on its PATH (2026-10-19: "claude: command
        # not found" after an upload). Print the install steps whenever the box lacks the claude binary.
        if [ "$DRY_RUN" -eq 0 ] && ! sshq "$SSH_HOST" 'test -x $HOME/.local/bin/claude || command -v claude >/dev/null'; then
            echo "Claude Code is NOT on the GPU yet. On the GPU, run once:"
            echo "    curl -fsSL https://claude.ai/install.sh | bash"
            echo "    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
            echo "    claude                     # log in once, then /exit"
            echo "    cd $GPU_REPO && claude --resume"
            echo "Then, inside that session: bash papers/p03-spatial-agent-bench/setup_gpu_box.sh (Isaac, node, the rest)."
        else
            echo "Done. On the GPU:  cd $GPU_REPO && claude --resume   (from the repo folder, not /workspace)"
        fi
        ;;

    --verify-repo)
        echo "=== Verify: $MAC_REPO vs github origin/$GIT_BRANCH ==="
        echo
        verify_repo
        echo
        if [ "$REPO_DIRTY" -ne 0 ] || [ "$REPO_BEHIND" -ne 0 ]; then exit 4; fi
        ;;

    --relocate)
        # The repo moved on this Mac, so its slug changed and claude --resume
        # can no longer see the old sessions. Rewrite the embedded paths and
        # fast-forward-merge them into the new slug. Safe to re-run: it is the
        # only way to sweep up a session that was still being written during
        # the move, since Claude Code resolves cwd once at startup.
        OLD_SLUG="$(slug "$OLD_REPO")"
        OLD_SESSIONS="$HOME/.claude/projects/$OLD_SLUG"

        echo "=== Relocate sessions (no SSH) ==="
        echo "    $OLD_REPO"
        echo "    ->  $MAC_REPO"
        echo

        [ -d "$OLD_SESSIONS" ] || { echo "FATAL: no sessions at $OLD_SESSIONS"; exit 1; }
        if [ "$OLD_SESSIONS" = "$MAC_SESSIONS" ]; then
            echo "FATAL: old and new paths give the same slug — nothing to relocate"
            exit 1
        fi

        echo "[1/2] rewrite  $OLD_REPO  ->  $MAC_REPO"
        rewrite_tree "$OLD_SESSIONS" "$STAGE" "$OLD_REPO" "$MAC_REPO"

        echo "[2/2] merge into $MAC_SESSIONS"
        merge_tree "$STAGE" "$MAC_SESSIONS"
        rm -rf "$STAGE"

        echo
        if [ "$DIVERGED" -gt 0 ]; then
            echo "WARNING: $DIVERGED file(s) diverged — nothing was overwritten."
            exit 3
        fi
        echo "Done. On the Mac:  cd $MAC_REPO && claude --resume"
        echo "The old slug dir is left intact as a full backup:"
        echo "    $OLD_SESSIONS"
        echo "Re-run this after ending any session that was live during the move."
        ;;

    --import-legacy)
        echo "=== Import legacy backup -> live Mac sessions (no SSH) ==="
        echo "    $LEGACY_DIR"
        echo "    ->  $MAC_SESSIONS"
        echo

        [ -d "$LEGACY_DIR" ] || { echo "FATAL: no legacy backup at $LEGACY_DIR"; exit 1; }

        echo "[1/2] rewrite  $GPU_REPO  ->  $MAC_REPO"
        rewrite_tree "$LEGACY_DIR" "$STAGE" "$GPU_REPO" "$MAC_REPO"

        echo "[2/2] merge into $MAC_SESSIONS"
        merge_tree "$STAGE" "$MAC_SESSIONS"
        rm -rf "$STAGE"

        echo
        if [ "$DIVERGED" -gt 0 ]; then
            echo "WARNING: $DIVERGED file(s) diverged — nothing was overwritten."
            exit 3
        fi
        echo "Done. On the Mac:  cd $MAC_REPO && claude --resume"
        echo "Once you are happy, the old folder can go:  rm -rf $LEGACY_BASE/.claude_sessions"
        ;;
esac
