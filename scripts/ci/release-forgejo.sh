#!/usr/bin/env bash
# Forgejo release helpers. Needs: curl, python3; env FORGEJO_TOKEN, SERVER_URL, REPO (owner/name).
#   release-forgejo.sh exists <tag>                       -> exit 0 if a release for <tag> exists
#   release-forgejo.sh create <tag> <sha> <title> <dist>  -> create release + upload assets
set -euo pipefail
api="${SERVER_URL:?}/api/v1/repos/${REPO:?}"
auth=(-H "Authorization: token ${FORGEJO_TOKEN:?}")
cmd=${1:?}; tag=${2:?}

case "$cmd" in
  exists)
    code=$(curl -s -o /dev/null -w '%{http_code}' "${auth[@]}" "$api/releases/tags/$tag")
    [ "$code" = 200 ] ;;
  create)
    sha=${3:?}; title=${4:?}; dist=${5:?}
    body=$(python3 -c 'import json,sys; print(json.dumps({"tag_name":sys.argv[1],"target_commitish":sys.argv[2],"name":sys.argv[3],"body":open(sys.argv[4],encoding="utf-8").read()}))' \
      "$tag" "$sha" "$title" "$dist/release-notes.md")
    id=$(curl -sf "${auth[@]}" -H 'Content-Type: application/json' -d "$body" "$api/releases" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
    for f in "$dist"/*; do
      [ "$(basename "$f")" = release-notes.md ] && continue
      curl -sf "${auth[@]}" -F "attachment=@$f" "$api/releases/$id/assets?name=$(basename "$f")" >/dev/null
      echo "uploaded $(basename "$f")"
    done
    echo "release: ${SERVER_URL}/${REPO}/releases/tag/$tag" ;;
  *) echo "unknown command: $cmd" >&2; exit 2 ;;
esac
