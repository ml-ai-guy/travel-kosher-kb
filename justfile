# Tools workspace and okf-check engine recipes.
# The pinned engine (.okf/engine.lock) is released for Linux (musl) only. On Linux it runs
# natively; on macOS it runs inside a Linux container (docker).

test:
    uv run --project tools pytest tools/tests -q

# Regenerate source/guide.raw.txt, source/tables/*.tsv and source/pages/*.png from the PDF.
extract:
    rm -rf source/tables
    cd tools && uv run python -m kb.extract ../source

# Download the pinned okf-check engine into .tools/ and verify archive + binary sha256.
okf-install:
    #!/usr/bin/env bash
    set -euo pipefail
    lock=.okf/engine.lock
    get() { grep -E "^$1=" "$lock" | head -1 | cut -d= -f2-; }
    sha256_of() { shasum -a 256 "$1" | cut -d' ' -f1; }
    version=$(get version); repo=$(get release_repo)
    case "$(uname -m)" in
      arm64|aarch64) arch=aarch64 ;;
      x86_64|amd64)  arch=x86_64 ;;
      *) echo "unsupported architecture: $(uname -m)" >&2; exit 1 ;;
    esac
    triple="${arch}-unknown-linux-musl"
    archive="okf-check-${version}-${triple}.tar.gz"
    want_archive=$(get "${arch}.archive_sha256"); want_bin=$(get "${arch}.binary_sha256")
    work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
    # The active gh account cannot see the private release repo; use the second account.
    GH_TOKEN=$(gh auth token --user guyernest) gh release download "okf-check-v${version}" \
      --repo "$repo" --pattern "$archive" --dir "$work"
    got=$(sha256_of "$work/$archive")
    [ "$got" = "$want_archive" ] || { echo "archive sha256 mismatch: expected $want_archive, got $got" >&2; exit 1; }
    [ "$(tar -tzf "$work/$archive")" = "okf-check" ] || { echo "unexpected archive members" >&2; exit 1; }
    tar -xzf "$work/$archive" -C "$work" --no-same-owner okf-check
    got=$(sha256_of "$work/okf-check")
    [ "$got" = "$want_bin" ] || { echo "binary sha256 mismatch: expected $want_bin, got $got" >&2; exit 1; }
    mkdir -p .tools
    install -m 0755 "$work/okf-check" .tools/okf-check
    echo "okf-check ${version} (${triple}) installed and verified in .tools/"

# Run the pinned engine (any arguments); in a Linux container when not on Linux.
okf *args:
    #!/usr/bin/env bash
    set -euo pipefail
    [ -x .tools/okf-check ] || { echo "run 'just okf-install' first" >&2; exit 1; }
    if [ "$(uname -s)" = Linux ]; then
      exec .tools/okf-check {{args}}
    fi
    case "$(uname -m)" in arm64|aarch64) plat=linux/arm64 ;; *) plat=linux/amd64 ;; esac
    img=okf-check-runner:git
    if ! docker image inspect "$img" >/dev/null 2>&1; then
      printf 'FROM alpine:3\nRUN apk add --no-cache git && git config --system --add safe.directory /w\n' \
        | docker build -q --platform "$plat" -t "$img" - >/dev/null
    fi
    exec docker run --rm --platform "$plat" -v "$PWD:/w" -w /w "$img" .tools/okf-check {{args}}

# Prove source/guide.txt has exactly the raw extraction's words, page by page (order may differ).
check-reference:
    cd tools && uv run python -m kb.reference ../source

# Prove every Hebrew sentence copied from the guide is in source/guide.txt; writes eval/unused-guide-text.md.
check-verbatim:
    cd tools && uv run python -m kb.verbatim ..

# Regenerate bundle/territories and bundle/categories from the tables in tools/data.
gen-graph:
    cd tools && uv run python -m kb.gen_graph ..

# Print the group membership list (for source/proofread.md).
group-membership:
    cd tools && uv run python -m kb.gen_graph .. --membership

# Regenerate the table rulings (bundle/rulings) and fish entries (bundle/fish) from source/guide.txt and tools/data/table-map.tsv.
gen-tables:
    cd tools && uv run python -m kb.gen_tables ..
    just link-rulings

# Rewrite the '## Broader ruling' section of every ruling and fish entry from the two graphs.
link-rulings:
    cd tools && uv run python -m kb.link_rulings ..

# Check territory/category graphs and rulings; writes eval/ties.md.
check-graph:
    cd tools && uv run python -m kb.graph ..

# Write eval/filenames.md: every file under bundle/ by folder, with titles and counts per type.
filenames:
    cd tools && uv run python -m kb.filenames ..

# Ask the published instance every question in eval/questions.tsv; writes eval/results.md.
# KB_MCP_URL overrides the test instance; KB_MCP_TOKEN is sent as a bearer token when set.
eval:
    cd tools && uv run python -m kb.evalrun ..

okf-check:
    just okf check bundle --base origin/main

check: test check-reference check-verbatim check-graph okf-check
