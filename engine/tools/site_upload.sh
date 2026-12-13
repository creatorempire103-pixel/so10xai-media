#!/bin/bash
# Upload files to so10xai.com public_html via Hostinger's TUS upload URL.
# usage: bash site_upload.sh "<url>" "<auth_key>" "<rest_auth_key>" <local_dir> <path-in-public_html> [more paths...]
# url/keys come from Hostinger hosting_files_generate-upload-url (username u119604142, domain so10xai.com).
U="$1"; A="$2"; R="$3"; D="$4"; shift 4; cd "$D"
for F in "$@"; do S=$(stat -c%s "$F")
 c1=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$U/$F?override=true" -H "X-Auth: $A" -H "X-Auth-Rest: $R" -H "Tus-Resumable: 1.0.0" -H "Upload-Length: $S" -H "Upload-Offset: 0")
 c2=$(curl -s -o /dev/null -w "%{http_code}" -X PATCH "$U/$F?override=true" -H "X-Auth: $A" -H "X-Auth-Rest: $R" -H "Tus-Resumable: 1.0.0" -H "Content-Type: application/offset+octet-stream" -H "Upload-Offset: 0" --data-binary "@$F")
 echo "$F $c1 $c2"; done
