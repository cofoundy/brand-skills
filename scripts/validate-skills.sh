#!/usr/bin/env bash
# Validate that every skill has a SKILL.md with `name:` and `description:` frontmatter,
# that every skill listed in the marketplace manifest exists on disk (and vice versa), and run tests/.
set -euo pipefail
cd "$(dirname "$0")/.."

fail=0

echo "→ Validating skills/*/SKILL.md frontmatter"
for dir in skills/*/; do
  name="${dir#skills/}"; name="${name%/}"
  f="${dir}SKILL.md"
  skill_ok=1
  if [[ ! -f "$f" ]]; then
    echo "  ✗ $name: missing SKILL.md"; fail=1; continue
  fi
  if ! grep -qE '^name:' "$f"; then echo "  ✗ $name: SKILL.md missing 'name:'"; fail=1; skill_ok=0; fi
  if ! grep -qE '^description:' "$f"; then echo "  ✗ $name: SKILL.md missing 'description:'"; fail=1; skill_ok=0; fi
  # Only the `brand` router is visible to the agent; every other skill is reached through it,
  # so its description costs no context per session.
  if [[ "$name" == "brand" ]]; then
    if grep -qE '^disable-model-invocation:[[:space:]]*true' "$f"; then echo "  ✗ brand: the router must stay model-invocable"; fail=1; skill_ok=0; fi
  elif ! grep -qE '^disable-model-invocation:[[:space:]]*true' "$f"; then
    echo "  ✗ $name: missing 'disable-model-invocation: true' (route it through skills/brand)"; fail=1; skill_ok=0
  elif ! grep -qF "\`$name\`" skills/brand/SKILL.md; then
    echo "  ✗ $name: not listed in the skills/brand routing table"; fail=1; skill_ok=0
  fi
  # The frontmatter must be valid YAML: installers (npx skills) silently SKIP a skill whose
  # frontmatter fails to parse — e.g. an unquoted description containing ": ".
  if ! python3 - "$f" <<'PY'
import sys, yaml
text = open(sys.argv[1], encoding="utf-8").read()
parts = text.split("---", 2)
try:
    data = yaml.safe_load(parts[1]) if len(parts) == 3 and not parts[0].strip() else None
except yaml.YAMLError as exc:
    print(f"    {str(exc).splitlines()[0]}"); sys.exit(1)
sys.exit(0 if isinstance(data, dict) else 1)
PY
  then echo "  ✗ $name: frontmatter is not valid YAML (quote values containing ': ')"; fail=1; skill_ok=0; fi
  [[ $skill_ok -eq 1 ]] && echo "  ✓ $name"
done

echo "→ Cross-checking marketplace manifest ↔ disk"
manifest=".claude-plugin/marketplace.json"

# Guard against the "conflicting manifests" load failure: if the marketplace entry
# lists skills explicitly while strict is not true, Claude Code refuses to load the
# plugin ("both plugin.json and marketplace entry specify components"). This is invisible
# to `claude plugin validate`, so lint it here.
if grep -qE '"skills"[[:space:]]*:' "$manifest" && ! grep -qE '"strict"[[:space:]]*:[[:space:]]*true' "$manifest"; then
  echo "  ✗ manifest lists \"skills\" explicitly but \"strict\" is not true — plugin will fail to load"; fail=1
fi

listed=$(grep -oE '"\./skills/[^"]+"' "$manifest" | sed 's|"./skills/||; s|"||')
for s in $listed; do
  [[ -d "skills/$s" ]] || { echo "  ✗ manifest lists skills/$s but it is missing on disk"; fail=1; }
done
for dir in skills/*/; do
  name="${dir#skills/}"; name="${name%/}"
  echo "$listed" | grep -qx "$name" || { echo "  ✗ skills/$name on disk but not in manifest"; fail=1; }
done

echo "→ Testing the tools and the promises of the repo"
python3 -m unittest discover -s tests || fail=1

[[ $fail -eq 0 ]] && echo "✓ all skills valid" || { echo "✗ validation failed"; exit 1; }
