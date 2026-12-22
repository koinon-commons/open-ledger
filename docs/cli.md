# open_ledger.cli

```text
open-ledger publish SOURCE --ids ID [ID ...] --ledger DIR [--withhold-results KEY ...] [--signing-key-id ID]
open-ledger verify DIR
open-ledger site DIR --out DIR
```

`publish` requires explicit ids; there is no publish-all. Exit codes: 0 success, 1 verification failed, 2 publish had no ids or none matched. See [File formats](formats.md#exit-codes-of-the-cli).

## Reference

::: open_ledger.cli
    options:
      members:
        - main
