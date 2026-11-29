#!/usr/bin/env bash
# Publish the current commit to a Hugging Face Space (Docker SDK).
# Usage: HF_TOKEN=hf_xxx scripts/deploy_space.sh <hf-username>/<space-name>
# The Space needs: secret GEMINI_API_KEY, variable SEC_USER_AGENT ("Name email") - set in the Space's Settings.
set -euo pipefail
SPACE="${1:?usage: deploy_space.sh <user>/<space>}"
: "${HF_TOKEN:?set HF_TOKEN to a Hugging Face write token}"

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
git archive HEAD | tar -x -C "$tmp"
# Spaces reads its config from YAML front matter in README.md; keep the GitHub README clean by adding it only here.
{ printf -- '---\ntitle: Ask My Docs\nemoji: 📄\ncolorFrom: blue\ncolorTo: indigo\nsdk: docker\napp_port: 7860\npinned: false\n---\n\n'; cat "$tmp/README.md"; } > "$tmp/README.new" && mv "$tmp/README.new" "$tmp/README.md"
cd "$tmp"
git init -q -b main && git add -A
git -c user.name="deploy" -c user.email="deploy@users.noreply.huggingface.co" commit -q -m "Deploy"
git push -f "https://user:${HF_TOKEN}@huggingface.co/spaces/${SPACE}" main
echo "Pushed. Build logs: https://huggingface.co/spaces/${SPACE}"
