#!/usr/bin/env bash
# Get the newest RELEASED copy of the skill's tools, with fallbacks, so a run never stops on "GitHub not reachable".
#
#   bash <this skill's folder>/bootstrap.sh <scratch dir>
#
# Only release tags (vX.Y.Z) are ever downloaded, never the tip of main, so an unreleased or accidental commit does
# not reach installs. First it lists the tags (a few bytes). When the installed copy (this folder) is already that
# version or newer, it is used as it is (SOURCE=installed). Likewise a copy fetched earlier in this session
# (SOURCE=cached). Otherwise it downloads that tag, and when the installed copy is older it prints one UPDATE line.
# Downloads try, in order, stopping at the first that works:
#   1. git clone --depth 1 --branch <tag>   (github.com)
#   2. the tag's tarball                    (codeload.github.com, then api.github.com, then github.com/archive)
#   3. Python's urllib for step 2           (when curl is missing)
# and otherwise falls back to a copy fetched earlier in this session (<scratch>/jss) or the installed copy.
# A download whose VERSION file does not match its tag is refused. A failed download never replaces a good copy.
# Last line, always:  TOOLS=<dir> VERSION=<v> SOURCE=<git|tarball|python|cached|installed|bundled>
# Exit 1 only when no copy with scripts exists anywhere (then the run cannot go on).
# JSS_REPO_URL replaces the git address (used by the self-test); tarball addresses are then skipped.
set -u
SCRATCH="${1:-/tmp}"
REPO="yaswanth8/job-search-skills"
SUB="skills/us-job-search-automation"
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$SCRATCH/jss"
TMP="$SCRATCH/jss.tmp.$$"
LOG="$SCRATCH/jss.log"
mkdir -p "$SCRATCH"; : > "$LOG"
SRC=""

good() { [ -f "$1/$SUB/VERSION" ] && [ -f "$1/$SUB/scripts/vet.py" ] && [ -f "$1/$SUB/SKILL.md" ]; }
note() { echo "$*" >> "$LOG"; }
GITURL="${JSS_REPO_URL:-https://github.com/$REPO}"
released() { good "$1" && [ "$(tr -d '[:space:]' < "$1/$SUB/VERSION")" = "$LATEST" ]; }   # the copy is what its tag says
highest() { grep -E '^[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -1; }

# 0. What is the newest release? Read only the tag names.
LATEST=""; REACHED=""
if command -v git >/dev/null 2>&1; then
  if REFS=$(timeout 30 git ls-remote --tags --refs "$GITURL" 2>>"$LOG"); then
    REACHED=1; LATEST=$(printf '%s\n' "$REFS" | sed -n 's#.*refs/tags/v##p' | highest)
  else note "git ls-remote failed"; fi
fi
if [ -z "$REACHED" ] && [ -z "${JSS_REPO_URL:-}" ]; then
  TAGS_URL="https://api.github.com/repos/$REPO/tags?per_page=100"; JSON=""
  if command -v curl >/dev/null 2>&1; then
    JSON=$(timeout 30 curl -fsSL "$TAGS_URL" 2>>"$LOG") && REACHED=1
  elif command -v python3 >/dev/null 2>&1; then
    JSON=$(timeout 30 python3 -I -c "import sys,urllib.request as r; print(r.urlopen(sys.argv[1], timeout=25).read().decode())" "$TAGS_URL" 2>>"$LOG") && REACHED=1
  fi
  LATEST=$(printf '%s' "$JSON" | grep -oE '"name": *"v[0-9.]+"' | sed 's/.*"v//; s/"$//' | highest)
fi
INSTALLED=""
[ -f "$HERE/scripts/vet.py" ] && [ -f "$HERE/VERSION" ] && INSTALLED=$(tr -d '[:space:]' < "$HERE/VERSION")
# A copy whose SKILL.md was replaced on its own (pasted or edited instructions instead of the zip) keeps its old VERSION
# and scripts. Say so plainly, because the generic UPDATE line below would read as if the zip itself were stale.
if [ -n "$INSTALLED" ] && [ -f "$HERE/SKILL.md" ]; then
  SKILLV=$(sed -n 's/^Version:[[:space:]]*\([0-9][0-9.]*\).*/\1/p' "$HERE/SKILL.md" | head -1)
  if [ -n "$SKILLV" ] && [ "$SKILLV" != "$INSTALLED" ]; then
    echo "UPDATE: the installed skill is mixed: its instructions (SKILL.md) say $SKILLV but its scripts and VERSION file are $INSTALLED, so only SKILL.md was replaced. Upload the full zip once to fix it: https://github.com/$REPO/raw/${LATEST:+v}${LATEST:-main}/dist/us-job-search-automation.zip (Customize > Skills, replace the old one)."
    MIXED=1
  fi
fi
newer() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]; }   # is $1 newer than $2
if [ -n "$LATEST" ]; then
  if [ -n "$INSTALLED" ] && ! newer "$LATEST" "$INSTALLED"; then
    echo "TOOLS=$HERE VERSION=$INSTALLED SOURCE=installed"; exit 0
  fi
  if good "$DEST" && ! newer "$LATEST" "$(tr -d '[:space:]' < "$DEST/$SUB/VERSION")"; then
    echo "TOOLS=$DEST/$SUB VERSION=$(cat "$DEST/$SUB/VERSION") SOURCE=cached"; exit 0
  fi
fi

# 1. git (one retry: the session's git proxy answers 429 when two transfers overlap)
if [ -n "$LATEST" ] && command -v git >/dev/null 2>&1; then
  for attempt in 1 2; do
    rm -rf "$TMP"
    if timeout 180 git clone --depth 1 -q --branch "v$LATEST" "$GITURL" "$TMP" >>"$LOG" 2>&1 && released "$TMP"; then SRC=git; break; fi
    note "git clone attempt $attempt failed"; [ -n "${JSS_REPO_URL:-}" ] && break; sleep 5
  done
fi

# 2. tarball with curl
URLS=""
[ -n "$LATEST" ] && [ -z "${JSS_REPO_URL:-}" ] && URLS="https://codeload.github.com/$REPO/tar.gz/refs/tags/v$LATEST https://api.github.com/repos/$REPO/tarball/v$LATEST https://github.com/$REPO/archive/refs/tags/v$LATEST.tar.gz"
if [ -z "$SRC" ] && command -v curl >/dev/null 2>&1; then
  for u in $URLS; do
    rm -rf "$TMP"; mkdir -p "$TMP"
    if timeout 120 curl -fsSL --retry 2 "$u" 2>>"$LOG" | tar xz -C "$TMP" --strip-components=1 2>>"$LOG" && released "$TMP"; then SRC=tarball; break; fi
    note "tarball failed: $u"
  done
fi

# 3. tarball with Python (no curl)
if [ -z "$SRC" ] && command -v python3 >/dev/null 2>&1; then
  for u in $URLS; do
    rm -rf "$TMP"; mkdir -p "$TMP"
    if timeout 120 python3 -I - "$u" "$TMP" >>"$LOG" 2>&1 <<'PY'
import io, sys, tarfile, urllib.request
url, dest = sys.argv[1], sys.argv[2]
data = urllib.request.urlopen(url, timeout=90).read()
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    for m in t.getmembers():
        parts = m.name.split("/", 1)
        if len(parts) < 2 or not parts[1] or m.issym() or m.islnk() or ".." in parts[1].split("/"):
            continue
        m.name = parts[1]
        t.extract(m, dest)
PY
    then released "$TMP" && { SRC=python; break; }; fi
    note "python download failed: $u"
  done
fi

if [ -n "$SRC" ]; then
  rm -rf "$DEST"; mv "$TMP" "$DEST"; TOOLS="$DEST/$SUB"
  GOT=$(tr -d '[:space:]' < "$TOOLS/VERSION")
  if [ -n "${MIXED:-}" ]; then :   # already explained above
  elif [ -n "$INSTALLED" ] && newer "$GOT" "$INSTALLED"; then
    echo "UPDATE: the installed skill is $INSTALLED and the latest is $GOT; this run uses $GOT. To get it without downloading each run (and when offline), download https://github.com/$REPO/raw/${LATEST:+v}${LATEST:-main}/dist/us-job-search-automation.zip and upload it in Customize > Skills, replacing the old one."
  elif [ -z "$INSTALLED" ]; then
    echo "UPDATE: this installed skill has no scripts, so every run downloads them and a run stops when GitHub is unreachable. Install the full zip instead: https://github.com/$REPO/raw/${LATEST:+v}${LATEST:-main}/dist/us-job-search-automation.zip (Customize > Skills, replace the old one)."
  fi
else
  rm -rf "$TMP"
  if good "$DEST"; then TOOLS="$DEST/$SUB"; SRC=cached
  elif [ -f "$HERE/scripts/vet.py" ] && [ -f "$HERE/VERSION" ]; then TOOLS="$HERE"; SRC=bundled
  else
    echo "GitHub could not be reached and this installed copy has no scripts/. Details: $LOG"
    echo "Fix: allow github.com and codeload.github.com in Claude's code-execution network settings, or install the full skill zip from https://github.com/$REPO/tree/main/dist"
    exit 1
  fi
  if [ -n "$REACHED" ] && [ -z "$LATEST" ]; then :   # reachable, nothing released yet: nothing to say
  else echo "NOTE: GitHub could not be reached (details in $LOG); using the $SRC copy. Allow github.com and codeload.github.com in Claude's code-execution network settings to get updates."; fi
fi
echo "TOOLS=$TOOLS VERSION=$(cat "$TOOLS/VERSION") SOURCE=$SRC"
