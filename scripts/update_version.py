import pathlib
p = pathlib.Path("pyproject.toml")
t = p.read_text()
t = t.replace("version = \\"1.0.5\\"", "version = \\"1.0.24\\"")
p.write_text(t)
print("OK")
