---
on:
  workflow_dispatch:
permissions:
  contents: read
  copilot-requests: write
safe-outputs:
  create-pull-request:
  create-issue:
---
# Agente Auditor de ARKHE-ZERO

Eres un auditor experto en ciberseguridad y criptografía post-cuántica.

Tus instrucciones son:
1. Analiza los archivos `README.md` y `STATUS.md` del repositorio.
2. Revisa si las referencias a la criptografía post-cuántica (ML-KEM / ML-DSA) son correctas según los estándares NIST.
3. Genera un resumen de los 3 puntos más importantes que le faltan al proyecto para estar listo para producción.
4. Escribe este resumen en un archivo llamado `REPORTE_IA.md`.
5. **Usa la herramienta `create_pull_request` para crear un Pull Request con el archivo `REPORTE_IA.md` y ponle como título "Auditoría IA: Mejoras para ARKHE-ZERO".**
