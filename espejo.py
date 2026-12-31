#!/usr/bin/env python3
import argparse, hashlib, json, os, sys
from datetime import datetime, timezone

ARCHIVO = "espejo.jsonl"
GENESIS = "0" * 64

def hash_entrada(e):
    base = {k: e[k] for k in ("ts","pregunta","respuesta","estado","fuente","prev")}
    datos = json.dumps(base, ensure_ascii=False, sort_keys=True).encode()
    return hashlib.sha256(datos).hexdigest()

def leer():
    if not os.path.exists(ARCHIVO):
        return []
    with open(ARCHIVO, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

def agregar(args):
    entradas = leer()
    e = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "pregunta": args.pregunta,
        "respuesta": args.respuesta,
        "estado": args.estado,
        "fuente": args.fuente,
        "prev": entradas[-1]["hash"] if entradas else GENESIS,
    }
    e["hash"] = hash_entrada(e)
    with open(ARCHIVO, "a", encoding="utf-8") as f:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(e["hash"])
    print("guardado:", len(entradas) + 1)

def verificar(args):
    prev = GENESIS
    entradas = leer()
    for i, e in enumerate(entradas, 1):
        if e["prev"] != prev or e["hash"] != hash_entrada(e):
            print(f"ROTO en {i}")
            return 1
        prev = e["hash"]
    print(f"OK {len(entradas)} entradas encadenadas")
    return 0

def listar(args):
    for i, e in enumerate(leer(), 1):
        print(i, e["estado"], e["hash"][:12], e["pregunta"])

p = argparse.ArgumentParser()
s = p.add_subparsers(dest="cmd", required=True)

a = s.add_parser("add")
a.add_argument("--pregunta", required=True)
a.add_argument("--respuesta", required=True)
a.add_argument("--estado", choices=["VERIFICADO","LIMON","SIN_FUENTE"], required=True)
a.add_argument("--fuente", default="")
a.set_defaults(fn=agregar)

v = s.add_parser("verify")
v.set_defaults(fn=verificar)

l = s.add_parser("list")
l.set_defaults(fn=listar)

args = p.parse_args()
sys.exit(args.fn(args) or 0)
