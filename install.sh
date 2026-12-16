#!/usr/bin/env bash
# Instala a skill directing-stickman-videos (versão original fixada) + as customizações deste repositório.
set -euo pipefail
UPSTREAM_SHA=026753a4c69bd0ea6c2612661e6bae767c0ef59f
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${HOME}/.claude/skills/directing-stickman-videos"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git -C "$TMP" init -q up
git -C "$TMP/up" remote add origin https://github.com/doorlessai/stickman-video-director.git
git -C "$TMP/up" sparse-checkout set skills/directing-stickman-videos
GIT_LFS_SKIP_SMUDGE=1 git -C "$TMP/up" fetch -q --depth 1 origin "$UPSTREAM_SHA"
GIT_LFS_SKIP_SMUDGE=1 git -C "$TMP/up" checkout -q FETCH_HEAD
rm -rf "$DEST"
mkdir -p "$(dirname "$DEST")"
mv "$TMP/up/skills/directing-stickman-videos" "$DEST"
cp -r "$HERE/arquivos/." "$DEST/"
(cd "$DEST" && npm ci --no-audit --no-fund --loglevel=error)
echo "directing-stickman-videos instalada em $DEST"
