#!/usr/bin/env bash
# Run Docling-Inference (cpu-latest) on a PDF via its REST API.
# Assumes a container is running and reachable at $DOCLING_URL (default localhost:8090).
#
# Start the container with:
#   docker run -d --name docling -p 8090:8080 \
#     -v hf_cache:/root/.cache/huggingface \
#     -v ocr_cache:/root/.EasyOCR \
#     ghcr.io/aidotse/docling-inference:cpu-latest
#
# First run pulls EasyOCR models (~2 GB), takes 30-60 s before /docs returns 200.

set -euo pipefail

INPUT="${1:?usage: run_docling.sh input.pdf [output.md]}"
OUTPUT="${2:-outputs/docling/full.md}"
URL="${DOCLING_URL:-http://127.0.0.1:8090}"

mkdir -p "$(dirname "$OUTPUT")"

echo ">> POSTing $INPUT to $URL/parse/file (this takes ~3-4 min on CPU for 10 pages)"
TMP=$(mktemp --suffix=.json)
curl -sS -X POST "$URL/parse/file" \
  -F "file=@${INPUT}" \
  -F 'data={"output_format":"markdown"}' \
  -o "$TMP" -w "HTTP %{http_code} | %{time_total}s\n"

python3 -c "
import json, sys
d = json.load(open('$TMP'))
if d.get('status') != 'Ok':
    print('error:', d, file=sys.stderr); sys.exit(1)
open('$OUTPUT', 'w').write(d['data']['output'])
print(f'wrote $OUTPUT ({len(d[\"data\"][\"output\"])} chars)')
"

rm -f "$TMP"
