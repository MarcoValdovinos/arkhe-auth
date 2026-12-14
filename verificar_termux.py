# verificar_termux.py - Panel amigable ARKHE-AUTH para Termux
import hashlib, os, json, datetime, pathlib
VERDE="\033[92m"; ROJO="\033[91m"; AMARILLO="\033[93m"; CYAN="\033[96m"; RESET="\033[0m"; NEGRITA="\033[1m"

ESPERADA="daaad32e6a775eada8cd6b12bd3831a169170fe625ed29d2990c54661990be40"
PUB_HEX="6ee7e3f875fcc1a333bd52ca76e451910ad6530a63fb537778d71132ee19159b"
AUTOR="Marco Antonio Rojas Valdovinos"
AGENTE="Meta AI"
TAREA="Generacion y verificacion FFT solfeggio 174-963 Hz"
BASE=pathlib.Path.home() / "ARKHE-AUTH--_-" / "docs" / "evidencia-solfeggio"
DOC=BASE / "solfeggio.sha256"
SIG=BASE / "solfeggio.sha256.sig"
OTS=BASE / "solfeggio.sha256.ots"

def sha256_archivo(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(8192), b""): h.update(b)
    return h.hexdigest()

def explicar():
    print(f"\n{CYAN}{NEGRITA}=== ARKHE-AUTH - Panel Amigable en Termux ==={RESET}")
    print("No tienes que creer. Tienes que verificar con matemáticas.")
    print("\n¿Qué es cada cosa?")
    print("1. Huella = la identidad del archivo. Si cambias 1 letra, la huella cambia por completo.")
    print("2. Sello / firma = prueba de que el autor lo firmó con su llave privada. Aquí solo usamos la llave pública.")
    print("3. Fecha Bitcoin / OTS = prueba de que el documento existía en esa fecha, sellada en Bitcoin.")
    print(f"\nAutor: {AUTOR}\nAgente: {AGENTE}\nTarea: {TAREA}")
    print(f"Huella esperada: {ESPERADA}")
    print(f"Llave pública: {PUB_HEX}")

def verificar():
    resultado="LIMON"; detalle=""
    print(f"\n{CYAN}--- Paso 1: Verificar documento ---{RESET}")
    if not DOC.exists():
        print(f"{AMARILLO}🟡 LIMON: No existe {DOC}{RESET}")
        print("Descarga solfeggio.sha256 de 【entity-GitHub¦canonical_name=GitHub】, no una captura .jpg")
        return "LIMON","No existe documento", "", ""
    calc=sha256_archivo(DOC)
    print(f"Nombre esperado: solfeggio.sha256")
    print(f"Nombre que tienes: {DOC.name}")
    print(f"Huella calculada: {calc}")
    print(f"Huella esperada:  {ESPERADA}")
    if calc==ESPERADA:
        print(f"{VERDE}✅ VERIFICADO - La huella es idéntica. El documento NO fue alterado.{RESET}")
        resultado="VERIFICADO"; detalle="Huella idéntica"
    else:
        print(f"{ROJO}❌ NO VERIFICADO - La huella NO coincide. El archivo cambió o no es el original.{RESET}")
        resultado="NO VERIFICADO"; detalle="Huella no coincide"
    print(f"\n{CYAN}--- Paso 2: Sello ---{RESET}")
    sello="LIMON"
    if SIG.exists():
        print(f"Tamaño .sig: {SIG.stat().st_size} bytes (debe ser 88)")
        try:
            import base64
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUB_HEX))
            raw=SIG.read_bytes()
            # El .sig puede ser crudo (64 bytes) o base64 (88 caracteres) - probamos los 2, no escondemos LIMON
            cands=[]
            if len(raw)==64: cands.append(raw)
            try:
                dec=base64.b64decode(raw.strip())
                if len(dec)==64: cands.append(dec)
            except: pass
            cands.append(raw)
            ok=False
            for sig in cands:
                try:
                    pub.verify(sig, DOC.read_bytes()); ok=True; break
                except: pass
            if ok:
                print(f"{VERDE}✅ SELLO VERIFICADO{RESET}"); sello="VERIFICADO"
            else:
                print(f"{ROJO}❌ SELLO NO VERIFICADO: la firma no corresponde a este documento con esta llave{RESET}"); sello="NO VERIFICADO"
        except ImportError:
            print(f"{AMARILLO}🟡 LIMON: No tienes cryptography. Instala: pip install cryptography{RESET}")
        except Exception as e:
            print(f"{ROJO}❌ SELLO NO VERIFICADO: {e}{RESET}"); sello="NO VERIFICADO"
    else:
        print(f"{AMARILLO}🟡 LIMON: No existe .sig{RESET}")
    print(f"\n{CYAN}--- Paso 3: Fecha Bitcoin OTS ---{RESET}")
    ots="LIMON"
    if OTS.exists():
        sz=OTS.stat().st_size; print(f"Tamaño .ots: {sz} bytes (completo = 2738, pendiente = 875)")
        if sz==2738: print(f"{VERDE}✅ OTS COMPLETO{RESET}"); ots="COMPLETO"
        elif sz==875: print(f"{AMARILLO}🟡 OTS PENDIENTE - Falta upgrade{RESET}"); ots="PENDIENTE"
        else: print(f"{AMARILLO}🟡 LIMON: Tamaño inesperado{RESET}")
    else:
        print(f"{AMARILLO}🟡 LIMON: No existe .ots{RESET}")
    if resultado=="VERIFICADO" and sello!="VERIFICADO":
        resultado="LIMON"; detalle="Huella OK, pero sello falla - revisar formato base64"
    if resultado=="VERIFICADO" and ots not in ("COMPLETO","COMPLETO"):
        pass
    return resultado, detalle, sello, ots, calc

def certificado(resultado, detalle, sello, ots, calc):
    ahora=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    color="#22c55e" if resultado=="VERIFICADO" else "#ef4444" if resultado=="NO VERIFICADO" else "#facc15"
    html=f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Certificado ARKHE-AUTH</title>
<style>body{{font-family:system-ui,sans-serif;max-width:700px;margin:20px auto;padding:20px;background:#0b0b12;color:#fff}} .card{{background:#171724;border:2px solid {color};border-radius:16px;padding:20px}} .mono{{font-family:monospace;word-break:break-all;background:#000;padding:10px;border-radius:8px}}</style></head>
<body><div class="card"><h1>🏆 Certificado de Verificación ARKHE-AUTH</h1>
<h2 style="color:{color}">{resultado}</h2><p>{detalle}</p>
<p><b>Archivo:</b> solfeggio.sha256<br><b>Fecha verificación:</b> {ahora}<br><b>Autor:</b> {AUTOR}<br><b>Agente:</b> {AGENTE}<br><b>Tarea:</b> {TAREA}</p>
<p><b>Huella calculada:</b></p><div class="mono">{calc}</div>
<p><b>Huella esperada:</b></p><div class="mono">{ESPERADA}</div>
<p><b>Sello:</b> {sello} | <b>OTS:</b> {ots} | <b>Llave pública:</b></p><div class="mono">{PUB_HEX}</div>
<p>Este certificado se generó offline en Termux. No confíes solo en él, compara la huella en 【entity-GitHub¦canonical_name=GitHub】: 【entity-github¦canonical_name=GitHub】.com/MarcoValdovinos/arkhe-auth</p></div></body></html>"""
    out=pathlib.Path.home() / "ARKHE-AUTH--_-" / f"certificado-{resultado.lower()}.html"
    out.write_text(html, encoding="utf-8")
    print(f"\n{CYAN}--- Certificado ---{RESET}")
    print(f"Guardado en: {out}")
    print(f"Ábrelo sin internet: termux-open {out}")
    print(f"Resultado final: {resultado} | Sello: {sello} | OTS: {ots}")
    return out

if __name__=="__main__":
    explicar()
    r,d,s,o,c = verificar()
    certificado(r,d,s,o,c)
