#!/bin/bash
# Uso: ./skills/arkhe-verify/scripts/verify-all.sh <file> <commit_sha> [commit_sig_sha] [commit_pq_sha]
# Ejemplo con tus anclas reales:
# ./skills/arkhe-verify/scripts/verify-all.sh public/index.html c162cbcdc6aa3422d99a4b20f9d9b2ad89c87367 3c9027d775717c5dacd3cad7c5cbbbe6b9f8e069 473a4fbc86b6ef97c69e6372944eb510dcf78c48
set -e
FILE="$1"; COMMIT="$2"; COMMIT_SIG="$3"; COMMIT_PQ="$4"
HASH=$(sha256sum "$FILE" | awk '{print $1}')
echo "VEREDICTO ARKHE:"
echo "- Archivo: $FILE"
echo "- SHA256: $HASH"
echo -n "- Anchor archivo: "
python3 -m api.anchor --verify "$HASH" "$COMMIT" && echo "  OK"
if [ -f "$FILE.sig" ] && [ -n "$COMMIT_SIG" ]; then
  SIG_HASH=$(sha256sum "$FILE.sig" | awk '{print $1}')
  echo -n "- Anchor firma Ed25519: "
  python3 -m api.anchor --verify "$SIG_HASH" "$COMMIT_SIG" && echo "  OK"
  echo -n "- Ed25519: "
  ./skills/arkhe-verify/scripts/verify-ed.sh "$FILE" "$FILE.sig"
fi
if [ -f "$FILE.pq.sig" ] && [ -n "$COMMIT_PQ" ]; then
  PQ_HASH=$(sha256sum "$FILE.pq.sig" | awk '{print $1}')
  echo -n "- Anchor firma PQ: "
  python3 -m api.anchor --verify "$PQ_HASH" "$COMMIT_PQ" && echo "  OK"
  echo -n "- ML-DSA-87: "
  ./skills/arkhe-verify/scripts/verify-pq.sh "$FILE" "$FILE.pq.sig"
fi
echo "- Conclusion: AUTENTICO"
