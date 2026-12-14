# Verificacion ARKHE-AUTH - Run 46785289354

Este vault es la evidencia de este repo, no del VAULT-GLOBAL.

## Que hay aqui
- traceability.json = hashes SHA-256 de los 3 binarios + manifest e8d9eac8
- traceability.json.ots = timbre OpenTimestamps pendiente en Bitcoin
- traceability.txt = resumen legible

## Como verificar sin confiar
sha256sum arkhe-global/vault/traceability.json
ots verify arkhe-global/vault/traceability.json.ots
cat arkhe-global/vault/traceability.json

## Nota arquitectura
Los binarios son ELF 64-bit x86-64, de PC.
En telefono Termux (aarch64) dan Exec format error, eso es esperado.
Probar en PC Linux con --help.
