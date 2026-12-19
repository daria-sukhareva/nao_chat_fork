#!/usr/bin/env bash
# Assembles the files one arm adds to the demo project, ready to copy into /app/kwwhat.
set -euo pipefail

usage() {
	echo "usage: $0 [--confirmatory] <A|B|N|D> <demo chat-bi dir> <output dir>" >&2
	exit 2
}

# --confirmatory swaps the dev dataset for the confirmatory cases (preregistration, section 9).
confirmatory=false
if [[ ${1:-} == --confirmatory ]]; then
	confirmatory=true
	shift
fi

[[ $# -eq 3 ]] || usage
arm=$1
demo_dir=$2
out_dir=$3
study_dir=$(cd "$(dirname "$0")" && pwd)

case $arm in
	A | N) overlays=(common) ;;
	B) overlays=(common arm-b) ;;
	D) overlays=() ;;
	*) usage ;;
esac

[[ -f $demo_dir/RULES.md ]] || { echo "No RULES.md in $demo_dir" >&2; exit 1; }
[[ ! -e $out_dir ]] || { echo "$out_dir already exists" >&2; exit 1; }
manifest="${out_dir%/}.json"
[[ ! -e $manifest ]] || { echo "$manifest already exists" >&2; exit 1; }

mkdir -p "$out_dir"
cp "$demo_dir/RULES.md" "$out_dir/RULES.md"
# Every arm carries the eval dataset, which the harness reads and the agent doesn't.
rsync -a "$study_dir/common/tests/" "$out_dir/tests/"

for overlay in ${overlays[@]+"${overlays[@]}"}; do
	rsync -a --exclude 'RULES.md.append' "$study_dir/$overlay/" "$out_dir/"
	if [[ -f $study_dir/$overlay/RULES.md.append ]]; then
		printf '\n' >>"$out_dir/RULES.md"
		cat "$study_dir/$overlay/RULES.md.append" >>"$out_dir/RULES.md"
	fi
done

# After the overlays, which copy common/tests/ again.
cases="$study_dir/../confirmatory/cases.jsonl"
if $confirmatory; then
	cp "$cases" "$out_dir/tests/evals/golden_dataset.jsonl"
fi

study_commit=$(git -C "$study_dir" rev-parse HEAD)
git -C "$study_dir" diff --quiet HEAD -- . || study_commit="$study_commit-dirty"
if $confirmatory && ! git -C "$study_dir" diff --quiet HEAD -- "$cases"; then
	study_commit="${study_commit%-dirty}-dirty"
fi

# The arm label and file hashes `nao evals --arm-manifest` checks the served project against.
{
	printf '{\n  "arm": "%s",\n  "study_commit": "%s",\n  "confirmatory": %s,\n  "files": {\n' "$arm" "$study_commit" "$confirmatory"
	(cd "$out_dir" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) | while read -r file; do
		printf '%s    "%s": "%s"' "${separator:-}" "$file" "$(shasum -a 256 "$out_dir/$file" | cut -d' ' -f1)"
		separator=$',\n'
	done
	printf '\n  }\n}\n'
} >"$manifest"
echo "Arm $arm assembled in $out_dir, manifest in $manifest"
