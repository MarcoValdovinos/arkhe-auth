def resolve(ark):
    ledger=_load(LEDGER,{})
    if ark not in ledger:
        return {"ark":ark,"status":404,"erc":{"who":"ARKHE-AUTH","what":"no existe","when":"","where":ark,"policy":"NR","commitment-level":"permanent"}}
    r=dict(ledger[ark])
    if r["status"]=="tombstoned":
        return {"ark":ark,"status":200,"mode":"description-only","erc":{"who":r["owner"],"what":r["title"],"when":r["created_at"],"where":ark,"policy":"NR | tombstoned","commitment-level":"permanent"},"note":"Objeto gone, identificador vive"}
    if r.get("hold") and r["hold"]["until"]>time.time():
        return {"ark":ark,"status":200,"mode":"description-only","hold":r["hold"],"erc":{"who":r["owner"],"what":r["title"],"when":r["created_at"],"where":ark,"policy":"NR | hold","commitment-level":"permanent"}}
    if r["status"] in ("reserved","unpublished"):
        return {"ark":ark,"status":404,"mode":"not-yet-public","note":"Reservado, resolver publico no lo ve"}
    if r["status"]=="published":
        return {"ark":ark,"status":302,"target":r["target"],"sha256":r["sha256"],"erc":{"who":r["owner"],"what":r["title"],"when":r["first_published_at"],"where":ark,"policy":"NP","commitment-level":"permanent"}}
    return {"ark":ark,"status":200,"mode":"description-only","erc":{"who":r["owner"],"what":r["title"],"when":r["created_at"],"where":ark,"policy":"NR","commitment-level":"permanent"}}
