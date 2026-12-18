AdGuard Home 1.0.2 with one change: DNS rewrites get their own TTL, set in Settings, DNS, Blocking mode, **Rewritten response TTL** (`filtering.rewrite_response_ttl` in `AdGuardHome.yaml`). Blocked answers keep Blocked response TTL. 0, the default, keeps the old behaviour.

Built from AdGuard Home's source at v1.0.2 (`f22b1d1a`) and [the patch in this repository](https://github.com/modjolt/adguardhome-rewrite-ttl/blob/main/rewrite-ttl/patch.diff) by [a public workflow](https://github.com/modjolt/adguardhome-rewrite-ttl/blob/main/.github/workflows/release.yml), which runs AdGuard Home's tests for the changed code and then the mod's checks on the downloaded file on Linux (x64 and ARM64), macOS Intel and Windows x64. The Apple silicon file was tried the same way on an Apple silicon Mac by hand, because GitHub had no Apple silicon runners free on release day. The ARMv7 file (Raspberry Pi with a 32-bit system) is built the same way but not tried. `gh attestation verify <file> --repo modjolt/adguardhome-rewrite-ttl` shows where a file was built.

To use it, stop AdGuard Home, put this `AdGuardHome` binary in place of yours (keep the old one), and start it again. Your `AdGuardHome.yaml` and data stay as they are. `AdGuardHome --version` says `v1.0.2-modjolt.1`. AdGuard Home's own updater is off in this build, so it does not replace itself with the official one; to go back, put your old binary back.

On a Mac, a file downloaded in a browser needs `xattr -d com.apple.quarantine AdGuardHome` before it starts.

Not made or endorsed by AdGuard. AdGuard Home is GPL-3.0; the source of this build is AdGuard Home v1.0.2 plus the patch linked above.
