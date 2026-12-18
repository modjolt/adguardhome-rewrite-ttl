<!-- modjolt:generated start -->

# AdguardTeam/AdGuardHome: Set a separate TTL for DNS rewrites: rewritten answers get their own…

**Amit Spitzer**

A community mod. Not reviewed by ModJolt. Not endorsed by AdGuardHome.

Set a separate TTL for DNS rewrites: rewritten answers get their own time-to-live (for example 300 seconds) instead of the blocked-response TTL, so devices stop re-asking every 10 seconds, while blocked answers keep their short TTL

![AdGuard Home's Blocking mode dialog: Blocked response TTL 10, and the new Rewritten response TTL field set to 300](images/rewrite-ttl.png)

_AdGuard Home's Blocking mode dialog: Blocked response TTL 10, and the new Rewritten response TTL field set to 300 (mod content `4208bcf65688`, 2026-12-18)._

## Use

**1.** Once, in Claude Code:

```text
/plugin install modjolt --marketplace modjolt/modjolt
```

**2.** There is no link to paste. The request appears when the mod is published. Until then this copy is the mod.

To run it yourself: approve it in your own terminal, then `modjolt use`.

Nothing from the mod runs until you approve it in your own terminal. ModJolt is tested with Node.js 20, 22 and 24.

## Share

Nothing is sent until you approve a publish plan in your own terminal. The repository would be under your GitHub account. The description would not call it an official ModJolt mod.

## Where it runs, and what was checked

| | Application runtime | Check record |
|---|---|---|
| macOS | Native. The checks ran the app on the host. | Code: commit `f22b1d1a1418` (from tag `v1.0.2`), mod content `4208bcf65688`. Environment: macOS 27.3 (Apple silicon), on the host. Checks: rewrite-ttl passed, rewrites-unchanged passed. Date: 2026-12-18. ModJolt 0.4.0-rc.6. |
| Linux | Not recorded. | Not recorded. |

ModJolt has not reviewed this mod. The author's own verification is not assumed: ModJolt runs every check again on your machine when you import it.

## What it does and does not do

It changes these files of AdguardTeam/AdGuardHome at commit `f22b1d1a1418` (from tag `v1.0.2`):

- `client_v2/src/__locales/en.json`
- `client_v2/src/api/model/dNSConfig.ts`
- `client_v2/src/components/DnsSettings/ServerConfig/blocks/BlockingModeDialog.tsx`
- `client_v2/src/initialState.ts`
- `client_v2/src/stores/dnsConfig.ts`
- `internal/dnsforward/filter.go`
- `internal/dnsforward/http.go`
- `internal/dnsforward/process.go`
- `internal/dnsforward/testdata/TestDNSForwardHTTP_handleGetConfig.json`
- `internal/dnsforward/testdata/TestDNSForwardHTTP_handleSetConfig.json`
- `internal/filtering/filtering.go`
- `openapi/openapi.yaml`

| Check | What it shows | Command |
|---|---|---|
| `rewrite-ttl` | proof: failed without the mod, passed with it | `python3 "$MODJOLT_CHECKS/ttl.py" rewrite` |
| `rewrites-unchanged` | guard: passed with and without the mod | `python3 "$MODJOLT_CHECKS/ttl.py" stock` |

It does not touch your existing copies of AdGuardHome or their data: your agent fetches a fresh copy. Undo restores code, not data the app stored while the mod ran. A check proves the behaviour it tests, not that the code is safe.

**Safety.** Someone else's code. Its checks, dependency install and build then run in the operating system's sandbox and with no network (the dependency download alone reaches package hosts, pinned by the lock file, and runs nothing; the rest of the install and builds then run sandboxed without network). The app then runs with your own rights.

## Licence

- Upstream: [AdguardTeam/AdGuardHome](https://github.com/AdguardTeam/AdGuardHome), GPL-3.0; its licence file: [UPSTREAM-LICENSE.txt](UPSTREAM-LICENSE.txt) (`LICENSE.txt`). The change follows the upstream licence.
- This repository's own files (checks, docs) are MIT ([LICENSE](LICENSE)), unless their creator says otherwise.
- This mod: Amit Spitzer
- Independent of the AdguardTeam/AdGuardHome project. Licence notices stay if the credit below is removed.

<!-- modjolt:generated end -->

Made with [ModJolt](https://github.com/modjolt/modjolt). This line may be removed. The licence notice stays.
