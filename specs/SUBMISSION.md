# Submitting ARP-1 to IETF

## Why

An Internet-Draft (I-D) gives the protocol formal standing. Anyone can
submit — you do not need IETF membership. Registration at
datatracker.ietf.org is free.

## Naming

`draft-valdovinos-arkhe-receipt-01`

Format: `draft-{author-lastname}-{topic}-{version}`. Version `00` is
initial, `01` after first revision.

## Timeline

| Step | What | When |
|---|---|---|
| 1 | Publish IETF Draft | next week |
| 2 | Post to `secdispatch@ietf.org` | +1 day |
| 3 | Feedback | +2-4 weeks |
| 4 | Revise draft (00 → 01) | +1 month |
| 5 | Request WG adoption (Security area) | +3 months |
| 6 | If adopted, becomes RFC track | 6-12 months |

## Convert markdown to RFC XML

Use `kramdown-rfc`:

    gem install kramdown-rfc2629
    kramdown-rfc2629 specs/arp-1.md > draft-valdovinos-arkhe-receipt-00.xml

Or write the XML manually in RFC 7991 format.

Alternative: submit as HTML/PDF via `datatracker.ietf.org/submit/`.

## What's needed

- `specs/arp-1.md` → RFC XML (or HTML/PDF)
- Author info: name, email, organization (optional)
- Abstract + Status + Security Considerations (§8) — already written
- IANA Considerations (§9) — already written

## Outreach (after submission)

- Python: PyPI `arkhe-auth`
- Security: post to `secdispatch@ietf.org`, `opensource-security@lists.openssf.org`
- AI community: LangChain Discord, CrewAI, AutoGen
- Academic: arXiv preprint of the protocol paper

## What makes it likely to succeed

1. **Test vectors** — already have (`specs/test-vectors/`)
2. **Working implementation** — `arkhe-auth`
3. **Clear problem statement** — §1.1
4. **Prior art comparison** — §1.3
5. **Honest scope** — §8 (what it does NOT prove)

The last is the most important. Protocols that overclaim get rejected.
