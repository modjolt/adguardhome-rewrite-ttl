# AdGuard Home, with a separate TTL for DNS rewrites

<!-- modjolt:generated start -->
<img src="images/modjolt-mark.png" alt="ModJolt" width="160">

**Official [ModJolt](https://github.com/modjolt/modjolt) mod.** ModJolt: you describe the feature you want in an app, Claude Code builds it, and ModJolt keeps it working when the app updates. Not endorsed by AdGuard.

![AdGuard Home's Blocking mode dialog: Blocked response TTL 10, and the new Rewritten response TTL field set to 300](images/rewrite-ttl.png)

Give your DNS rewrites their own TTL. Home Assistant, your NAS and the printer get an answer that clients keep for 5 minutes, instead of asking again every 10 seconds, and blocked domains keep their short TTL, so unblocking still works at once. For [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) **1.0.2**.

```text
$ dig @192.168.1.2 homeassistant.home.lan
homeassistant.home.lan.  300  IN  A  192.168.1.10
$ dig @192.168.1.2 ads.example.com
ads.example.com.         10   IN  A  0.0.0.0
```

[Asked for since March 2020](https://github.com/AdguardTeam/AdGuardHome/issues/1518) (75 thumbs-up). People in the thread see Home Assistant and Uptime Kuma fill the query log with the same rewritten names; the latest comment is from 16 December 2026.

**Get it.** One file in place of your AdGuard Home binary. On Linux x64:

```bash
curl -fsSL https://github.com/modjolt/adguardhome-rewrite-ttl/releases/download/v2/AdGuardHome_linux_amd64.tar.gz | tar xz
```

Stop AdGuard Home, keep your old binary, put `AdGuardHome/AdGuardHome` in its place and start it again. Your `AdGuardHome.yaml` stays as it is, and `AdGuardHome --version` says `v1.0.2-modjolt.1`. [All downloads](https://github.com/modjolt/adguardhome-rewrite-ttl/releases/latest): Linux (x64, ARM64, ARMv7), macOS (Apple silicon and Intel) and Windows.

**Asked for in** [AdGuardHome #1518](https://github.com/AdguardTeam/AdGuardHome/issues/1518) ([our answer](https://github.com/AdguardTeam/AdGuardHome/issues/1518#issuecomment-7837780786)).

## Install

**Runs on macOS.** Not tried on Linux yet.

**1.** Once, in Claude Code:

```text
/plugin install modjolt --marketplace modjolt/modjolt
```

**2.** Paste:

```text
Give me AdguardTeam/AdGuardHome with this exact mod: https://github.com/modjolt/adguardhome-rewrite-ttl/tree/aa1e5ab4c9d8a5b6de0c4c256fec08170fd182ce/rewrite-ttl and nothing else. Use ModJolt from its Claude Code plugin; if ModJolt is not installed, stop and ask me to run /plugin install modjolt --marketplace modjolt/modjolt first. Use a fresh copy of the AdGuard Home version the mod names. Show me what the mod changes and stop for my own approval before any third-party code runs. Then open the working app.
```

Nothing from the mod runs until you approve it in your own terminal. The link is pinned to commit `aa1e5ab4c9d8a5b6de0c4c256fec08170fd182ce`.

## What it does and does not do

A new setting, **Rewritten response TTL**, sits under Blocked response TTL in Settings, DNS, Blocking mode. In `AdGuardHome.yaml` it is `filtering.rewrite_response_ttl`, and in the API `rewrite_response_ttl` in `/control/dns_config`.

- **Rewritten answers** get it: the DNS rewrites table and `$dnsrewrite` rules, also a rewrite to another name (a CNAME). Names from the hosts file go through the same code and get it too; the checks cover the first two.
- **Blocked answers keep** Blocked response TTL, so a domain you unblock works again after a few seconds.
- **0 means as before**: rewrites follow Blocked response TTL. 0 is the default, so nothing changes until you set it.
- **Answers from your upstream servers** keep their own TTL, as before.

**Good to know.**

- One TTL for all rewrites. A TTL per rewrite, which one maintainer suggested in the thread, is not part of this.
- Clients may cache rewrites for the whole TTL, so after you change a rewrite, a client can see the old address until it runs out.

**Tests.** The checks start AdGuard Home with the mod, add a rewrite, a rewrite to another name, a `$dnsrewrite` rule and a blocking rule, and read the TTL of the real DNS answers: 300 for the three rewrites and 10 for the block, also after a restart, from the value saved in `AdGuardHome.yaml`. A second check makes sure that without the setting every answer still follows Blocked response TTL. AdGuard Home's own Go tests for DNS, filtering and the web server pass, and the web interface passes its type check.

**Create.** Ask Claude to extend this mod and keep these checks. That stays on your machine until you share it.

**Share.** A mod you publish is a community mod under your name. It is not an official ModJolt mod.

## Checks and the tested code

| | Application runtime | Check record |
|---|---|---|
| macOS | Native. | 2026-12-18, on a Mac. Code: AdGuard Home v1.0.2, mod tree `aa1e5ab4c9d8a5b6de0c4c256fec08170fd182ce`. Evidence: `rewrite-ttl/images/rewrite-ttl.png` in that tree. Checks: `rewrite-ttl` and `rewrites-unchanged`. |
| Linux | The app can run on Linux. | Not recorded. |

Checked with Node.js 22. Needs Go 1.27 or newer; Node.js builds the web interface. The download at the top needs neither Go nor ModJolt.

## Licence

Independent mod, not endorsed by AdGuard; the code change follows AdGuard Home's GPL-3.0 licence ([UPSTREAM-LICENSE](rewrite-ttl/UPSTREAM-LICENSE)); this repository's own files (checks, docs) are MIT ([LICENSE](LICENSE)).

Made with [ModJolt](https://github.com/modjolt/modjolt). Make the feature. Keep the change. Share the feature, not the fork.
<!-- modjolt:generated end -->
