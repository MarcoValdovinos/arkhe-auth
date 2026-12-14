import hashlib, json, pathlib, datetime
base = pathlib.Path("arkhe-global/vault")
latest = sorted(base.glob("auth-*"))[-1]
artifacts = []
for f in sorted(latest.rglob("*")):
    if f.is_file():
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        artifacts.append({"name": f.name, "path": str(f), "sha256": h, "size": f.stat().st_size})
data = {
  "manifest": "e8d9eac8",
  "run_id": latest.name,
  "repo": "MarcoValdovinos/ARKHE-AUTH--_-",
  "created": datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "artifacts": artifacts,
  "gobernanza": "51% Humano / 49% IA [PROPUESTA]"
}
(base / "traceability.json").write_text(json.dumps(data, indent=2))
print(json.dumps(data, indent=2))
