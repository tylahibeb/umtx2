# UMTX2 PS5 Host

> Custom fork of [idlesauce/umtx2](https://github.com/idlesauce/umtx2) with a modern UI and enhanced payload management.

**Disclaimer:** For educational and personal use only. Use at your own risk.

---

## What is this?

A web-based PS5 jailbreak host. Open it in your PS5 browser, pick your firmware, and go. No setup, no installation, no computer needed — just point your PS5 browser to the URL and you're set.

## Features

- **One-click jailbreak** — Select your firmware version, hit the button, done
- **Built-in payload manager** — Browse and send payloads directly from the UI, no extra tools needed
- **Auto-updating payloads** — Stays current with the latest releases from GitHub, updated twice daily
- **Customizable launcher** — Reorder payloads and choose the Quick Launch sequence, delay, and versions
- **Multi-version support** — Pick specific payload versions, not just the latest
- **Firmware compatibility checks** — Warns you if a payload doesn't match your firmware
- **Settings & developer options** — Fine-tune your experience, hide payloads you don't use, enable debug mode
- **PS5-optimized UI** — Designed for DualSense navigation and the PS5 browser
- **Optional offline support** — Enable Save for offline use in Settings, then bookmark the offline page

## Payload order and Quick Launch

Open Settings before starting the jailbreak. Expand **Payload order** and use **Up / Down** to arrange the Settings grid and payload menu. New payloads are appended to your saved order; **Reset order** restores the maintained catalog order.

Expand **Quick Launch** to choose and arrange its payloads, set a delay from 0 to 30 seconds, or hide the button. By default it sends kstuff-ng, then ShadowMountPlus with a 3-second delay. Turn on **Use versions selected in Settings** to use your version choices; otherwise it uses each payload's default version. Changes are saved in this browser. Existing saved sequences stay intact; use **Reset Quick Launch** to adopt the current defaults.

Quick Launch can include payloads hidden from the menu. It checks the entire sequence for missing payloads, firmware compatibility, and sender-mode support before sending anything. It waits for each successful send/execution, then applies your delay; this does not confirm the receiving application is ready. A failure stops the remaining steps. Selected nondefault versions may need internet even with offline caching enabled.

## Optional offline caching

Offline caching is **off by default**. Open the gear icon, turn on **Save for offline use**, and stay online until the status says **Ready for offline use**. Bookmark the offline page that opens; use that bookmark to launch without internet. The regular site address remains an online entry.

The download includes the site and maintained default payload versions only. Other selected versions, including the uploaded 1.15 kstuff test builds, may need internet. Turn the switch off while online to stop offline downloads and return to online mode. Already saved files are not erased by the switch.

Existing users may see “Site is obsolete” once while the old automatic cache is retired. Reopen the site while online, then reload to get the new Settings control. [Caching behavior and cleanup instructions](docs/offline-caching.md).

## Supported Firmwares

1.00 through 5.50

## Payloads

20+ payloads ready to go:

etaHEN, elfldr, ftpsrv, websrv, gdbsrv, klogsrv, shsrv, ps5debug, ps5debug-dizz, byepervisor, backpork, kstuff, kstuff-ng, kstuff-toggle, libhijacker, ps5-versions, rp-get-pin, ShadowMountPlus, WebKit Autoloader Installer, GTA VI FPS Unlocker, VI-Patch, VoidShell, Sonic Loader, and more.

- **WebKit Autoloader Installer** — Installs the upstream homescreen app and cached autoloader page on an already jailbroken PS5. Reboot once after installation. This is a setup tool; keep it out of routine Quick Launch sequences. Initial version: 0.8.4.
- **kstuff-ng (Beta)** — A separate kstuff option, initially version 1.02. Use one kstuff variant per session. Upstream advertises 1.00–13.60 support, but UMTX2's own exploit still supports 1.00–5.50.
- **Uploaded kstuff 1.15 builds** — Select `1.15-dr-test3` or `1.15-dr-test6-stable` under the existing experimental kstuff entry. The user expects these builds to target 4.xx; neither is hardware-tested here. The filename `stable` is not a verified stability claim. The existing 1.13 test8 REST default is unchanged. These builds are not included in the default Quick Launch sequence.
- **LeonidaLoader (Beta)** — LeonidaMenu v0.7.1 for GTA VI Story Mode 01.002.001 adds Lua/Luau mods, an animated theme and hunger and thirst meters. Requires ps5debug. Back up your story save and close GTA VI completely before updating from v0.7. Existing settings and translations can stay. The host, Payload Manager and offline cache default to v0.7.1. The host also offers v0.7, v0.6 and v0.5b. Firmware 4.xx remains unverified.
- **Vice Suite** — Recommended auto-loader v1.4.1 for offline GTA VI Story Mode, PPSA38500 v01.002.001. Requires etaHEN and matching ps5debug-NG on port 744. Load before the game; open with R3 + D-Pad Right. Placed first among the GTA payloads near the top of the default list. By [voidgrain](https://github.com/voidgrain/vice-suite), based on [XeMo](https://github.com/insertwhatever/basic-menu-src), under [CC BY-NC-SA 4.0](https://github.com/voidgrain/vice-suite/blob/v1.4.1/LICENSE); binary unchanged.
- **[GrandTheftMenu](https://github.com/APOTHEKKER/GrandTheftMenu)** — PS5 Story Mode menu for GTA VI PPSA38500 v01.002.001. The recommended loader includes ViceTuner, so skip the standalone GTA VI FPS Unlocker. Load before the game and press L3 + R3 + L1 + R1 together to open the menu. Firmware 4.xx is unverified.
- **PS5 MVFG** — Recommended resident frame-generation launcher, initially v0.9, for GTA VI PPSA38500 v01.002.001 on PS5 and PS5 Pro. Requires kstuff and your own Lossless Scaling 3.2.2.0 `Lossless.dll` at `/data/ps5-lsfg/Lossless.dll`, including for MOTION/FSR3. Close the game before loading; open the menu with L1 + R1 + touchpad. Avoid overlapping game patches. Included in the host, Payload Manager catalog and default offline cache.

WebKit Autoloader, kstuff-ng, PS5 MVFG, Vice Suite and GrandTheftMenu track future stable GitHub releases and retain one version each. See [compatibility evidence and build hashes](docs/payload-compatibility.md) for firmware rules, provenance and remaining hardware checks.

## How to Use

### Option A: Browser (recommended)

1. Open the host URL on your PS5 browser
2. Tap **Jailbreak** for full kernel exploit, or **Webkit-only** for sender-only mode
3. Select and run payloads from the menu
4. Hit the gear icon (top right) to manage settings — show/hide payloads, pick versions, check cache
5. Press **L2** to open the URL redirector

### Option B: PKG Install

1. Download `PPSX43000-KemalSanli UMTX 2.pkg` from [GitHub Releases](https://github.com/kemalsanli/umtx2/releases)
2. Install the PKG on your jailbroken PS5 (via etaHEN, WebDAV, FTP, etc.)
3. Launch the app from your home screen — it opens the UMTX 2 host directly

## Hosting

Live at: [https://kemalsanli.github.io/umtx2/](https://kemalsanli.github.io/umtx2/)

### Custom Payload Repository (for PS5 Payload Manager)

This host also publishes its catalog as a JSON file in the format consumed by [itsPLK/ps5-payload-manager](https://github.com/itsPLK/ps5-payload-manager) (see `CUSTOM_REPOSITORIES.md`). To install the catalog in PS5 Payload Manager, open **Settings → Manage Sources → Add Source** and paste:

```
https://tylahibeb.github.io/umtx2/payloads.json
```

Catalog contents: one default entry per visible payload, plus any versions explicitly listed in `catalogVersions` (deprecated/`sourceType: custom` payloads are filtered out). Each item includes an optional SHA-256 `checksum` for download verification and an auto-derived `category` (Networking / Game / Hack / Tools / Uncategorized).

The two uploaded kstuff 1.15 builds appear as separately named entries in Payload Manager. They remain grouped as selectable versions under `kstuff-fpkg-test` in this host. These extra catalog entries do not change the host default or add those versions to its offline cache.

### Self-hosted

If you'd rather run your own instance (LAN-only, custom domain, or fully offline / air-gapped), use the companion repo:

**[kemalsanli/umtx2-self-hosted](https://github.com/kemalsanli/umtx2-self-hosted)** — Docker scaffolding that mirrors this repo. `docker compose up -d --build` and point your PS5 browser at `http://<your-server>:8080`. An internal cron pulls fresh payload metadata twice a day, so your instance stays in sync without manual updates. For offline servers, every push to this repo automatically produces a self-contained bundle (scaffolding + frozen snapshot) under the [self-hosted releases](https://github.com/kemalsanli/umtx2-self-hosted/releases) — download, extract, run.

## Credits & Special Thanks

**Special thanks to [idlesauce](https://github.com/idlesauce)** for the original UMTX2 host — this project wouldn't exist without their work on the kernel exploit, payload system, and the entire host implementation.

Additional credits to the PS5 homebrew community and all payload developers whose tools make this ecosystem possible:

- **[etaHEN](https://github.com/etaHEN/etaHEN)** — [LightningMods](https://github.com/LightningMods), [Buzzer](https://github.com/Buzzer), [sleirsgoevy](https://github.com/sleirsgoevy), [ChendoChap](https://github.com/ChendoChap), [astrelsky](https://github.com/astrelsky), [illusion](https://github.com/illusion), [CTN](https://github.com/CTN), [SiSTR0](https://github.com/SiSTR0), [Nomadic](https://github.com/Nomadic)
- **ps5-payload-dev** — [john-tornblom](https://github.com/john-tornblom) ([websrv](https://github.com/ps5-payload-dev/websrv), [ftpsrv](https://github.com/ps5-payload-dev/ftpsrv), [klogsrv](https://github.com/ps5-payload-dev/klogsrv), [shsrv](https://github.com/ps5-payload-dev/shsrv), [gdbsrv](https://github.com/ps5-payload-dev/gdbsrv), [elfldr](https://github.com/ps5-payload-dev/elfldr))
- **[ps5debug](https://github.com/idlesauce/ps5debug)** — [SiSTR0](https://github.com/SiSTR0), ctn123, [Dizz](https://github.com/Dizz), [golden](https://github.com/golden), [idlesauce](https://github.com/idlesauce)
- **[ps5-kstuff](https://github.com/EchoStretch/kstuff)** — [sleirsgoevy](https://github.com/sleirsgoevy), [EchoStretch](https://github.com/EchoStretch), [john-tornblom](https://github.com/john-tornblom), [LightningMods](https://github.com/LightningMods), [BestPig](https://github.com/BestPig), [zecoxao](https://github.com/zecoxao), [buzzer-re](https://github.com/buzzer-re)
- **[kstuff-lite](https://github.com/drakmor/kstuff-lite)** — [drakmor](https://github.com/drakmor) (Performance optimized fork)
- **[kstuff-ng](https://github.com/EchoStretch/kstuff-ng)** — [EchoStretch](https://github.com/EchoStretch), [sleirsgoevy](https://github.com/sleirsgoevy), [drakmor](https://github.com/drakmor), and [upstream contributors](https://github.com/EchoStretch/kstuff-ng/releases/tag/v1.02)
- **[WebKit Autoloader](https://github.com/itsPLK/ps5-webkit-autoloader)** — [itsPLK](https://github.com/itsPLK) and [upstream contributors](https://github.com/itsPLK/ps5-webkit-autoloader/blob/v0.8.4/README.md#credits)
- **[ShadowMountPlus](https://github.com/drakmor/ShadowMountPlus)** — [drakmor](https://github.com/drakmor), [VoidWhisper](https://github.com/VoidWhisper), [BestPig](https://github.com/BestPig), [EchoStretch](https://github.com/EchoStretch), [Gezine](https://github.com/Gezine), [earthonion](https://github.com/earthonion), [LightningMods](https://github.com/LightningMods), [john-tornblom](https://github.com/john-tornblom)
- **VoidShell** — [VoidWhisper](https://github.com/VoidWhisper) ([Ko-fi](https://ko-fi.com/voidwhisper))
- **[Sonic Loader](https://git.earthonion.com/soniciso/sonicloader)** — soniciso, [VoidWhisper](https://github.com/VoidWhisper) (Lapy JB Daemon), [earthonion](https://git.earthonion.com/earthonion) (Web-based PS5 management dashboard)
- **[Byepervisor](https://github.com/EchoStretch/Byepervisor)** — [SpecterDev](https://github.com/SpecterDev), [ChendoChap](https://github.com/ChendoChap), [flatz](https://github.com/flatz), [fail0verflow](https://github.com/fail0verflow), [Znullptr](https://github.com/Znullptr), [kiwidog](https://github.com/kiwidog), [sleirsgoevy](https://github.com/sleirsgoevy), [EchoStretch](https://github.com/EchoStretch), [LightningMods](https://github.com/LightningMods), [BestPig](https://github.com/BestPig), [zecoxao](https://github.com/zecoxao), [TheOfficialFloW](https://github.com/TheOfficialFloW)
- **[BackPork](https://github.com/BestPig/BackPork)** — [BestPig](https://github.com/BestPig) (System library sideloading)
- **[libhijacker](https://github.com/illusion0001/libhijacker)** — [illusion0001](https://github.com/illusionyy), [astrelsky](https://github.com/astrelsky)
- **PSFree** — obhq (WebKit exploit framework)
- **[Browser AppCache Remover](https://github.com/Storm21CH/PS5_Browser_appCache_remove)** — [Storm21CH](https://github.com/Storm21CH)
- **[Mashm4n](https://www.reddit.com/u/Mashm4n)** — PS5 fPKG creation for UMTX 2
- **[TheOfficialFloW](https://github.com/TheOfficialFloW)**, [sleirsgoevy](https://github.com/sleirsgoevy), [fail0verflow](https://github.com/fail0verflow), [SpecterDev](https://github.com/SpecterDev), [ChendoChap](https://github.com/ChendoChap), [flatz](https://github.com/flatz) — PS5 security research
- **[shahrilnet](https://github.com/shahrilnet)**, n0llptr — UMTX implementations
- **All PS5 homebrew community members**

Individual payloads retain their original licenses. Check the respective GitHub repositories or the Licences button in the app for details.

## License

See [LICENSE](LICENSE) for details.
