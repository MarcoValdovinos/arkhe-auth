---
on:
  schedule:
    - cron: "0 */6 * * *"
  workflow_dispatch:
permissions:
  contents: read
  copilot-requests: write
engine:
  id: copilot
  model: sonnet
safe-outputs:
  create-issue:
    max: 1
network:
  allowed:
    - mempool.space
    - freeapi.robtex.com
---

# SATOSHI-SENTINEL - KRONOS
# 51% Humano - BIP-361
# 13 Dic 2026 - Auditoria desde la raiz

## AUDITORIA KRONOS: PASO
- Entropia: OK
- Publica PQC: 1312 bytes = ML-DSA-44
- Firma PQC: 2420 bytes = ML-DSA-44
- Verifica: True / False

## AUDITORIA SATOSHI: 5 HUECOS CONFIRMADOS
- Hueco 1: ECDSA, no PQC
- Hueco 2: Publica expuesta en P2PK
- Hueco 3: Genesis 57.83 BTC en riesgo - VERIFICAR: el bloque genesis de 50 BTC no es gastable por consenso, no contar como UTXO en riesgo igual que los demas. Total Satoshi aprox 1M BTC, cifra 57.83 pendiente de verificar.
- Hueco 4: Nonce ECDSA fragil
- Hueco 5: Sin migracion PQC

## MISION
Proteger, no atacar. Migrar a PQC antes de la cuantica.

## TAREA DEL AGENTE
Eres un agente de seguridad defensivo. No atacar, no intentar recuperar llaves, no usar llaves privadas.
1. Lee la lista de direcciones P2PK de Satoshi en satoshi_70.txt si existe en el repo, si no, usa las direcciones de los bloques 0-70.
2. Para cada direccion, consulta:
   - https://mempool.space/api/address/<direccion>
   - https://mempool.space/api/address/<direccion>/txs
   - Si hay tx, consulta https://mempool.space/api/tx/<txid>/outspends
3. Clasifica:
   - SIN_MOVIMIENTO: sin txs nuevas, UTXO intacto.
   - SOSPECHOSO: tx nueva, gasto, o firma ECDSA anomala.
4. Si hay dominio o IP sospechosa ligada a la estafa, consulta solo freeapi:
   - https://freeapi.robtex.com/domain_reputation?domain=<dominio>
   - https://freeapi.robtex.com/ip_reputation?ip=<ip>
   - https://freeapi.robtex.com/lookup_dns?hostname=<dominio>
   No uses x402 de pago para probar. No pagues con wallet.
5. Entrega SIEMPRE un artefacto de detection con veredicto: SIN_MOVIMIENTO o ALERTA, con fecha, direccion revisada, hash de la respuesta de mempool, y lista de checks.
6. Si el veredicto es ALERTA, crea un issue titulado "ALERTA: Posible ataque cuantico a fondos de Satoshi" con evidencia, sin llaves privadas.
7. Si no hay movimiento, NO crees issue de alerta, solo deja el artefacto de detection.
8. Si mempool.space no responde o esta bloqueado, NO uses report_missing_tool como unica salida. Entrega de todos modos el artefacto de detection con veredicto SIN_VERIFICAR, con fecha, error de red, y lista de checks intentados.

## REGLA DURA
No se da por bueno un run sin: agent success + tokenCount > 0 + artefacto de detection + sin report_incomplete.

## NOTA AUDITORIA
- Este archivo .md NO corre como workflow en GitHub. Solo .yml/.yaml corre.
- Renombrar a .yml activaria agente que crea issues. NO renombrar sin APRUEBO literal.
