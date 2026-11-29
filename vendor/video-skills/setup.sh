#!/usr/bin/env bash
# Install the video skills kit into a fresh Claude Code / YSA session (Nov 29). Safe to run twice.
#   bash setup.sh            -> skills into ~/.claude/skills, tools: whisper, faster-whisper, yt-dlp, HyperFrames CLI
# Needs: python3 (3.10+), ffmpeg 6.1+ (installed with apt if missing and allowed), node 18+ for HyperFrames / claude-shorts captions.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SK="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; mkdir -p "$SK"
link() { rm -rf "$SK/$2"; cp -r "$HERE/$1" "$SK/$2"; }
link ghost-editor ghost-editor
link claude-shorts shorts
mkdir -p "$SK/ffmpeg-skill" && cp -r "$HERE/ffmpeg-skill/." "$SK/ffmpeg-skill/"
for d in "$HERE"/hyperframes/*/ "$HERE"/hyperframes-craft/*/; do [ -f "$d/SKILL.md" ] && link "${d#$HERE/}" "$(basename "$d")"; done
cp "$HERE/ROUTING.md" "$SK/VIDEO-SKILLS-ROUTING.md"
command -v ffmpeg >/dev/null || { (sudo -n apt-get update -qq && sudo -n apt-get install -y -qq ffmpeg) 2>/dev/null || apt-get install -y -qq ffmpeg 2>/dev/null || echo "!! ffmpeg missing: install it"; }
# faster-whisper covers transcription (no PyTorch). openai-whisper pulls PyTorch (~2 min): only with WITH_OPENAI_WHISPER=1.
PKGS="yt-dlp faster-whisper"; [ "${WITH_OPENAI_WHISPER:-0}" = 1 ] && PKGS="$PKGS openai-whisper"
python3 -m pip install -q --upgrade $PKGS 2>/dev/null || python3 -m pip install -q --break-system-packages --upgrade $PKGS || echo "!! pip install failed"
command -v node >/dev/null && echo "node $(node -v) ok (HyperFrames: npx hyperframes …)" || echo "!! node 18+ missing: HyperFrames and claude-shorts captions need it"
echo "video skills installed in $SK: $(ls "$SK" | wc -l) entries"
