import hashlib, hmac, json, time

CLAVE = b"clave-secreta-de-prueba-no-usar-en-prod"
cadena = []
prev = "GENESIS"

def sella(accion, quien, porcentaje):
    global prev
    registro = {
        "prev": prev,
        "accion": accion,
        "quien": quien,
        "porcentaje": porcentaje,
        "tiempo": int(time.time())
    }
    canon = json.dumps(registro, sort_keys=True).encode()
    registro["integrity_hmac_NO_ES_FIRMA"] = hmac.new(CLAVE, canon, hashlib.sha256).hexdigest()
    registro["hash"] = hashlib.sha256(canon + registro["integrity_hmac_NO_ES_FIRMA"].encode()).hexdigest()
    prev = registro["hash"]
    cadena.append(registro)
    return registro

sella("Humano propone contrato 10k / 6 meses", "humano", "51%")
sella("IA optimiza borrador y clausulas", "ia", "49%")
sella("Humano aprueba y ejecuta", "humano", "51%")

for r in cadena:
    print(r["quien"], r["porcentaje"], r["accion"][:30], "->", r["hash"][:12])

# Verificacion: si alguien cambia la accion, el hash ya no cuadra
copia = dict(cadena[1])
copia["accion"] = "IA cambia monto a 100k"
canon = json.dumps({k: copia[k] for k in ["prev","accion","quien","porcentaje","tiempo"]}, sort_keys=True).encode()
nuevo_hmac = hmac.new(CLAVE, canon, hashlib.sha256).hexdigest()
print("TAMPER DETECTADO" if nuevo_hmac != cadena[1]["integrity_hmac_NO_ES_FIRMA"] else "OK")
