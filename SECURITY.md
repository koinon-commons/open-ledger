# Security policy

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub security advisories on this repository (Security tab, "Report a vulnerability"). Do not open a public issue for a suspected vulnerability.

## Scope

In scope:

- Flaws that let a change to a ledger entry, or the removal or reordering of entries, pass `verify` undetected.
- Flaws that leave an original value in a redacted entry.
- Flaws in the static site generator that inject unsafe content into the generated pages.

Please note the design limits:

- The ledger is tamper-evident, not tamper-proof. Anyone with write access to the files can alter them; `verify` detects this but cannot prevent it, and it cannot detect replacement of the whole ledger with a newly built one.
- Signing is optional. A ledger without a key is reported as unsigned and offers no proof of who published it.

## Data

This project collects no data. It runs locally and offline and sends nothing anywhere.
