# Payload firmware compatibility audit

Original audit reviewed 2026-10-19. Covers the **49 retained payload entries**, their audited default versions, configured rules, generated metadata and browser filtering. Upstream evidence was checked at the default release/tag where available. This is a documentation/source audit, **not execution on a PS5**.

The host’s kernel exploit supports the 29 firmware points in `document/en/ps5/offsets/`, from 1.00 through 5.50. A payload supporting newer firmware does not extend the host exploit. A firmware rule also cannot certify dependency patches, console model, peripherals, game versions or individual payload features.

## Policy and fixes

- `.github/payloads.yaml` is authoritative. `supportedFirmwares: []` means **no maintained firmware filter**, not verified support everywhere. Missing rules behave the same way. Arbitrary README/topic mentions never become enforced restrictions.
- A trailing-dot rule such as `"4."` matches a major family. A full version such as `"4.03"` or `"7.01.01"` matches exactly. Invalid configured rules fail validation.
- Exact source tables replace broad prefixes where available. This restores supported 1.xx/2.xx entries and excludes documented unsupported firmware points.
- Refresh fingerprints include firmware rules, so compatibility-only updates are detected. Offline cache hashes are regenerated; opted-in PS5 clients must finish updating their cache and reload to use the new map/UI. Offline caching is now optional; see [the cache guide](offline-caching.md).
- Rules remain **per payload**, audited against the default shown below. Historical selectable versions can have narrower support. This audit does not certify every historical binary against every firmware; version-specific compatibility remains a separate limitation.

## Every payload

“No extra filter” is a display policy. Read the evidence/limits column before treating it as support.

| Payload ID | Audited default | Maintained policy | Evidence and limits |
| --- | --- | --- | --- |
| `kstuff-lite` | 1.2-dr-test2 | 46 exact points (3.00–12.70) | [Source](https://raw.githubusercontent.com/drakmor/kstuff-lite/1.2-dr-test2/prosper0gdb/offsets.c). Source has an explicit 3.00–12.70 offset table. Replaced broad major prefixes with those exact points; 1.xx/2.xx remain excluded. |
| `kstuff-fpkg-test` | 1.13-dr-test8-rest | `4.` (1.13 test6 user report; 1.15 expected target) | A user reported that 1.13 test6 worked on 4.xx. Both test8 variants and the added 1.15 test3/test6 builds remain unverified on hardware. The 1.15 builds target 4.xx by user expectation, not a test result. [Local metadata](../document/en/ps5/payloads/kstuff-fpkg-test/metadata.json). |
| `webkit-autoloader` | 0.8.4 | 52 maintained points (3.00–13.60) | [README](https://github.com/itsPLK/ps5-webkit-autoloader/blob/v0.8.4/README.md), [runtime gate](https://github.com/itsPLK/ps5-webkit-remote-loader/blob/d5eb3f3743057dddf51665296d11b4fd17b4e903/src/wobkot_adapter.js#L28). Known firmware points within upstream's numeric 3.00–13.60 runtime range; not an upstream enumerated allowlist. Uses the PS5 installer ELF, not the PC host tools. Requires an already jailbroken console and ELF loader. Installs a homescreen app and cached page; reboot once afterward. This does not extend UMTX2's own exploit range. Hardware behavior is unverified. |
| `kstuff-ng` | 1.02 | 67 exact points (1.00–13.60) | [Release](https://github.com/EchoStretch/kstuff-ng/releases/tag/v1.02), [source table](https://github.com/EchoStretch/kstuff-ng/blob/v1.02/src/core/offsets.c). Exact source cases bounded by the release's stated 1.00–13.60 support. Upstream calls 1.02 Beta despite GitHub's non-prerelease flag. Load as an alternative to other kstuff variants; source detects an already loaded kstuff. Hardware behavior is unverified. |
| `shadowmountplus` | 1.7-beta5fix1 | No extra filter | [Source](https://raw.githubusercontent.com/drakmor/ShadowMountPlus/1.7-beta5fix1/README.md). Removed the 3/4/5-only cap: the pinned README explicitly includes 2.00. Requires Kstuff-lite v1.07+; the default beta release warns against using etaHEN. This is conditional support, not a standalone firmware guarantee. |
| `etahen` | 2.5B | 52 exact points (1.00–10.60) | [Source](https://raw.githubusercontent.com/etaHEN/etaHEN/2.5B/Source%20Code/bootstrapper/source/main.cpp). Added the documented 1.xx/2.xx support. The pinned bootstrap uses its embedded Byepervisor below 3.00; embedded exploit and libhijacker source tables include the configured points through 10.60; release notes advertise kstuff/cheats only through 10.01. These tables differ from standalone Byepervisor 1.1. |
| `nanodns` | 0.4 | No extra filter | [Source](https://github.com/drakmor/nanoDNS/blob/0.4/README.md). No firmware matrix. Generic SDK consumer; no justified firmware allowlist. |
| `pldmgr` | 0.6.3 | No extra filter | [Source](https://github.com/itsPLK/ps5-payload-manager/blob/v0.6.3/README.md#standalone--manual-loading). No firmware matrix. Current[] should not trigger auto-detection from incidental README mentions. |
| `elf-arsenal` | 1.6.23 | No extra filter | [Source](https://git.etawen.dev/soniciso/elf-arsenal). No maintained filter. Upstream access was denied by this environment’s network policy (proxy CONNECT 403), so a numerical support range could not be verified. Per-feature unsupported-firmware messages in the local binary are not a whole-payload support matrix. |
| `websrv` | 0.35 | No extra filter | [Source](https://github.com/ps5-payload-dev/websrv/blob/v0.35/README.md). No numeric firmware matrix; relies on supported ELF loader/SDK. |
| `ftpsrv` | 0.21.1 | No extra filter | [Source](https://github.com/ps5-payload-dev/ftpsrv/blob/v0.21.1/README.md). Known limitation is SELF reading on some pre-4 firmware, not total payload incompatibility. No justified whole-payload exclusion. |
| `gdbsrv` | 0.9 | No extra filter | [Source](https://github.com/ps5-payload-dev/gdbsrv/blob/v0.9/README.md). No numeric firmware matrix; relies on supported ELF loader/SDK. |
| `klogsrv` | 0.9 | No extra filter | [Source](https://github.com/ps5-payload-dev/klogsrv/blob/v0.9/README.md). No numeric firmware matrix; relies on SDK runtime and privileged /dev/klog access. |
| `shsrv` | 0.20 | No extra filter | [Source](https://github.com/ps5-payload-dev/shsrv/blob/v0.20/README.md). No numeric firmware matrix; relies on supported ELF loader/SDK. |
| `elfldr` | 0.26 | No extra filter | [Source](https://github.com/ps5-payload-dev/elfldr/blob/v0.26/README.md). No numeric firmware matrix; initial injection uses kernel-exploit loader 9020. Do not infer range from dated exploit links. |
| `byepervisor` | 1.1 | 12 exact points (1.00–2.70) | [Source](https://raw.githubusercontent.com/EchoStretch/Byepervisor/1.1/README.md). Retained the exact completed-firmware list from release 1.1. Do not broaden it to every 1.xx/2.xx firmware. |
| `ps5debug-ng` | 1.3.2 | 52 exact points (3.00–13.60) | [Source](https://github.com/OpenSourcereR-dev/ps5debug-NG/blob/1.3.2/README.md#supported-firmwares). Added the explicit firmware allowlist from the pinned 1.3.2 README and installer switch. The installer aborts outside recognized points; 1.xx/2.xx are not supported. |
| `leonida-loader` | 0.7.1 | No extra filter | Uploaded LeonidaMenu v0.7.1 for GTA VI 01.002.001, Loader 1.9. Its README requires ps5debug and gives no firmware test results. The [author site](https://goodfeelings.cc/leonida) describes general compatibility, with no specific 4.xx verification for this build. [Local metadata](../document/en/ps5/payloads/leonida-loader/metadata.json). |
| `hearbridge` | 1.3.6 | No extra filter | [Source](https://github.com/X-F1REBALL-X/HearBridge-PS5/blob/v1.3.6/README.md). Added stable 1.3.6 with no maintained numerical filter. Upstream describes a unified firmware build and console Bluetooth support. Needs an ELF loader and A2DP/SBC headphones or speaker; no microphone. Hardware behavior on this host’s firmware was not tested. Stable releases only; exclude firmware-specific and MediaTek test assets. |
| `orbit-store` | 1.3.5 | No extra filter | [Source](https://github.com/saawant12/orbit-store-ps5/blob/v1.3.5/README.md). ELF/browser path needs a homebrew ELF environment, loader, internet for direct downloads and writable storage. Upstream gives no numeric firmware allowlist; behavior depends on firmware, loader and ShadowMount version. Library requires the ShadowMount v1 local API. Native FFPKG requirements (kstuff and ShadowMountPlus) are separate. Hardware behavior is unverified. |
| `ps5-game-compressor` | 1.0.4 | No extra filter | [Source](https://github.com/juma-sayeh/PS5-Game-Compressor/blob/v1.0.4/README.md#requirements). No firmware matrix. Actual capability depends on SMP and KStuff Lite, cannot label [] as guaranteed all-firmware support. |
| `cheatrunner` | 0.18 | No extra filter | [Source](https://github.com/notmaj0r/CheatRunner/blob/v0.18/README.md#requirements). No numeric firmware matrix; leave [] as no extra filter, not verified compatibility. |
| `vice-suite` | 1.4.1 | Major families `4.` through `13.` | [README](https://github.com/voidgrain/vice-suite/blob/v1.4.1/README.md), [release](https://github.com/voidgrain/vice-suite/releases/tag/v1.4.1). Recommended `ViceSuiteAutoLoader.elf` for GTA VI PPSA38500 01.002.001, offline Story Mode. Upstream requires etaHEN and matching ps5debug-NG on port 744. Filter follows advertised 4.xx–13.60+ families, not an exact source table or test matrix; only 13.40 is reported live-verified. Standard ELF-loader delivery on 9021 is untested here. |
| `grand-theft-menu` | 0.8.2 | No extra filter | [PS5 requirements](https://github.com/APOTHEKKER/GrandTheftMenu/blob/v0.8.2/docs/INSTALLATION.md). GTA VI Story Mode only, PPSA38500 01.002.001. No firmware range is documented. Support for 4.xx remains unverified. |
| `ps5-mvfg` | 0.9 | No extra filter | [README](https://github.com/Swordpdf/ps5-mvfg/blob/v0.9/README.md), [release](https://github.com/Swordpdf/ps5-mvfg/releases/tag/v0.9). Recommended resident `auto-mvfg120.elf` serves both PS5 and Pro. Requires GTA VI PPSA38500 01.002.001, kstuff, ELF loader 9021 and the user's own Lossless Scaling 3.2.2.0 DLL, even for MOTION/FSR3. README reports 4.03/4.50/4.51 working; unmatched firmware uses an untested generic profile, so reported test points are not an exclusive allowlist. Exact v0.9 release was not tested on a base PS5 upstream; no hardware testing here. |
| `ps5-fpsunlocker-gta6` | 1.30 | No extra filter | [README](https://github.com/HSgod/ps5-fpsunlocker-gta6/blob/v1.30/README.md), [source](https://github.com/HSgod/ps5-fpsunlocker-gta6/blob/v1.30/src/gtavi-unlockfps.c). Requires GTA VI v01.002.001, title IDs PPSA01547/PPSA29660/PPSA38500, and an ELF loader. Load before the game. No whole-payload firmware matrix; the 8.40 write-method threshold is not an allowlist. Release 1.30 adds experimental frame generation. Hardware behavior is unverified; avoid overlapping game patches such as VI-Patch. |
| `vi-patch` | 1.9.1 | No extra filter | [README](https://github.com/ZiZc3/VI-Patch/blob/v1.9.1/README.md), [source](https://github.com/ZiZc3/VI-Patch/blob/v1.9.1/src/vipatch.c). Uses the standalone `vi-patch.elf`, not the XML ZIP. Requires GTA VI PPSA38500 v01.002.001/v01.002.002; load before the game. No whole-payload firmware matrix; optional ShellCore HFR patterns do not justify an allowlist. Do not combine with VI-Patch XML or overlapping game patches. Custom radio uses the local ELF loader on port 9021. No repository-level license was found; retain Unknown. Hardware behavior is unverified. |
| `ps5debug-dizz` | 0.0.1-r2 | No extra filter | [Source](https://github.com/idlesauce/ps5debug/blob/v0.0.1-r2/readme.md). Upstream readme is lowercase readme.md. No firmware matrix; preserve [] without claiming universal verification. README explicitly unfinished debugger. |
| `ps5-versions` | 1.0 | No extra filter | [Source](https://raw.githubusercontent.com/SiSTR0/ps5-versions/v1.0/source/main.c). Removed the unsupported 1–4-only cap. Pinned source uses loader-provided dlsym/sysctl rather than firmware-specific offsets. No numerical support matrix or hardware verification for other versions was found. |
| `rp-get-pin` | 0.1.1 | No extra filter | [Source](https://github.com/idlesauce/ps5-remoteplay-get-pin/blob/v0.1.1/README.md). No numeric firmware matrix. Offline activated account required; some users need reboot. No justified narrowing. |
| `backpork` | 0.1 | No extra filter | [Source](https://raw.githubusercontent.com/BestPig/BackPork/0.1/README.md). No maintained firmware filter. Upstream documents library patches working on 7.61 and says lower firmware needs additional untested patches. A successful payload load would not establish game/library backport compatibility on this host. |
| `kstuff-lite-echostretch` | 1.11 | 67 exact points (1.00–13.60) | [Source](https://github.com/EchoStretch/kstuff-lite/releases/tag/v1.11). Added the omitted 1.xx/2.xx and 13.xx points. Release 1.11 and its source cover the exact configured 1.00–13.60 firmware table. |
| `kstuff-lite-1200-only` | 1.1-dr | `12.00` | [Source](https://github.com/drakmor/kstuff-lite/releases/tag/1.1-dr). Restricted this special local asset to exactly 12.00, rather than all 12.xx. Still forced hidden; it is not the generic drakmor release binary. |
| `kylin-core` | 2.0.0-community-lite | 45 exact points (4.03–13.60) | [Source](https://raw.githubusercontent.com/aydencharles/kylin-core-release/v2.0.0-community-lite/README.md). Corrected the lower bound to 4.03 and included the documented upper range through 13.60 using known firmware points. The pinned README writes the minimum as 4.0.3. 4.00/4.02 are excluded. |
| `bfpilot` | 0.4.4 | No extra filter | [Source](https://github.com/ItsBlurf/BFpilot/blob/v0.4.4/README.md). Removed the fabricated 4-only restriction. The pinned compatibility strategy says there are no firmware-specific offsets; older/newer firmware use different installer identities. Upstream reports testing only on 11.60, so host firmware behavior is unverified. |
| `webkit-cache-remover` | 1.02 | No extra filter | [Source](https://github.com/vladimir-cucu/ps5-webkit-cache-remover/blob/v1.02/README.md). Tested 4.51 is not an exclusive allowlist. No justified firmware narrowing. Other host firmware points unverified. |
| `kstuff-echostretch` | 1.6.7 | 33 exact points (3.00–10.01) | [Source](https://github.com/EchoStretch/kstuff/releases/tag/v1.6.7). Release 1.6.7 advertises 3.00–10.01. Rules now list the known firmware points within that range; no 1.xx/2.xx support inferred. |
| `kstuff` | 1.5 | `3.`, `4.`, `5.` | [Source](https://github.com/EchoStretch/ps4jb-payloads/releases/tag/kstuff-ps5). Original configured repository/release returned 404. Retained the existing 3/4/5 policy for this legacy 1.5 binary; compatibility remains unverified. Newer similarly named projects do not certify it. |
| `kstuff-toggle` | 0.2 | 22 exact points (3.00–7.61) | [Source](https://raw.githubusercontent.com/EchoStretch/kstuff-toggle/0.2/main.c). Pinned 0.2 source has an explicit 3.00–7.61 firmware switch; use its exact table. Requires kstuff already running. Cases for 1.xx/2.xx do not toggle. |
| `kstuff-toggle-ps5` | 0.6 | 47 exact points (3.00–13.20) | [Source](https://raw.githubusercontent.com/EchoStretch/kstuff-toggle/0.6/main.c). Pinned 0.6 source supplies an exact table through 13.20; requires running kstuff. The locally supplied PS5 variant is not independently attested as built from that source. |
| `kstuff-toggle-ps4` | 0.6 | 47 exact points (3.00–13.20) | [Source](https://raw.githubusercontent.com/EchoStretch/kstuff-toggle/0.6/main.c). Pinned 0.6 source supplies an exact table through 13.20; requires running kstuff. This means the PS4 game patches on a PS5, not a PS4-console binary. Local variant/source identity is unverified. |
| `kstuff-toggle-both` | 0.6 | 47 exact points (3.00–13.20) | [Source](https://raw.githubusercontent.com/EchoStretch/kstuff-toggle/0.6/main.c). Pinned 0.6 source supplies an exact table through 13.20; requires running kstuff. Local combined variant/source identity is unverified. |
| `libhijacker` | 1.160 | `3.`, `4.` | [Source](https://github.com/illusion0001/libhijacker-game-patch). Original repository and documented mirror README requests returned 404. Retained the 3/4 policy for local 1.160; compatibility unverified. Do not infer support from current forks. |
| `ps5debug` | 1.0b5 | `3.`, `4.`, `5.` | [Source](https://github.com/GoldHEN/ps5debug). Original GoldHEN repository returned 404. Retained the 3/4/5 rule for local 1.0b5, with compatibility unverified; maintained forks are separate payloads. |
| `ps5-hen` | dev-latest | 25 exact points (1.00–4.51) | [Source](https://raw.githubusercontent.com/cragson/ps5-hen/ab93d63e816d1a1aeeef349726630ba377c71843/README.md). Pinned development commit documents exact firmware through 4.51. Replaced broad 1/2/3/4 prefixes with that list; 5.xx remains excluded. |
| `sonicloader` | 1.6.0-elf-arsenal-rebrand | No extra filter | [Source](https://git.earthonion.com/soniciso/sonicloader). Deprecated and forced hidden. Upstream access was denied by network policy (proxy CONNECT 403). Local default bytes match Elf Arsenal 1.6.0 exactly; that relationship does not establish firmware compatibility. |
| `appcache-remove` | 1.0 | No extra filter | [Source](../document/en/ps5/main.js). JavaScript action implemented by this host, with no downloaded binary. Follows the host exploit/ROP/syscall availability; WebKit-only mode has user-access limits. Deletion behavior was not tested on hardware. |
| `umtx2-host` | 1.0 | No extra filter | [Source](../document/en/ps5/payloads/umtx2-host/metadata.json). Local custom ELF with no upstream source/build provenance or support table configured. Retained no filter; compatibility is unverified. Binary contains this fork’s Pages URL. |
| `phu-overlay` | 1.15.0-alpha | 46 exact points (3.00–12.70) | [Source](../.github/payloads.yaml). Added exact 3.00–12.70 points matching the configured description and firmware table strings in the local ELF, excluding 1.xx/2.xx. Requires kstuff. Evidence is provisional: no upstream source/provenance URL is supplied, and strings do not prove runtime support. |

## Important uncertainty

- Legacy `kstuff`, `libhijacker`, and GoldHEN `ps5debug` sources are unavailable. Their existing rules are retained rather than replaced with claims from other binaries/forks.
- Elf Arsenal and Sonic Loader upstreams were blocked by this environment’s network policy. This does not establish that those projects are unavailable publicly.
- `umtx2-host` and PHU are locally supplied binaries without an upstream source/provenance URL. PHU’s description and binary table corroborate its lower bound, but do not replace source or hardware validation.
- Most SDK utilities publish no numerical firmware matrix. Their no-filter policy is retained with that uncertainty documented. WebKit Cache Remover is explicitly tested upstream only on 4.51; BFpilot only on 11.60. Those tests do not establish exclusive allowlists.
- BackPork’s library backport patches and FTP’s documented pre-4 SELF-read stalls are feature limitations, not evidence that a successful payload launch guarantees its intended operation.

## HearBridge release selection

The added `hearbridge` entry automatically tracks stable GitHub releases. `includePrereleases: false` prevents 1.3.7-beta.1 from replacing stable 1.3.6. `sourceExcludePatterns` skips historical `*-fw*.elf` and `*-mtk-test.elf` variants before asset selection and while preserving existing versions. These globs apply to release asset names, not archive members.

Eight normal stable releases were imported, 1.0.0 through 1.3.6. Each downloaded ELF matched GitHub’s published SHA-256 digest. Default 1.3.6 is 744,056 bytes, SHA-256 `7b1a1b4a9a44db0723692a83718ebca63ecef38875a53a41328950f2cfa6877c`. Control UI port 8090 is separate from payload injection port 9021. Its built-in Bluetooth bridge supports SBC audio; it does not require a USB Bluetooth dongle.

## Orbit Store release selection

The `orbit-store` entry tracks stable GitHub releases with the configured filename pattern `orbit_store.elf`. In the requested release this selects the console ELF; desktop installers and the native FFPKG app are separate assets. Requested version 1.3.5 was imported initially; the normal updater keeps only the three newest stable releases by publication date (`maxVersions: 3`). Older versions are removed from metadata and disk after successful updates. App Beta branding is separate from GitHub’s release prerelease flag.

The downloaded ELF is 41,997,992 bytes, SHA-256 `561a8e8015d9564d44e32b58a84e1294ea7043e96146110801a9f62ad99ac93b`, verified against GitHub’s asset digest and corroborated by the official payload feed/build information. Its browser UI port is 34177; ELF injection uses 9021. See the [getting-started guide](https://github.com/saawant12/orbit-store-ps5/blob/v1.3.5/guides/getting-started.md) for the distinct ELF, native app and desktop workflows. No numeric firmware restriction is inferred from app/service versions or game installation limits.

## Uploaded kstuff test builds

`kstuff-fpkg-test` offers five user-supplied prereleases under one host entry. The existing 1.13 test8 REST remains its default in the host, the Payload Manager catalog and the offline cache. All five versions are selectable in the host's payload settings. This payload is not included in the default Quick Launch sequence.

The two 1.15 uploads also have separately named entries in the flat Payload Manager catalog through `catalogVersions`. Those entries point to their exact binaries and checksums; they do not change the grouped host entry or its default. Only maintained default versions are included in the host's offline cache, so selecting either 1.15 upload can require internet.

| Uploaded file | Bytes | SHA-256 |
| --- | ---: | --- |
| `kstuff1.13-fpkg-dr-test8-rest.elf` | 1,845,320 | `127332652374157b8ee0f5eb1128976f9055b88df5da89c0c54183e9c326fc7f` |
| `kstuff1.13-fpkg-dr-test8-rest-fast.elf` | 1,845,320 | `221fa41c43597677c1153d5224174be9062105c0c9a3379e96cb45d278aa52fc` |
| `kstuff-fpkg-1.13-dr-test6.elf` | 1,818,680 | `b1f60c1ec1685904d396da16710dc9d5676bf0880abf74c65459c886010b9443` |
| `kstuff-1.15-dr-test3.elf` | 1,927,240 | `1139fcae59e6094de0fc2a78352af4fa70542d17d057e2935d154c530d4a790a` |
| `kstuff-1.15-dr-test6-stable.elf` | 1,927,240 | `3e2d7b1b9eebc7fc8ee41f52c123037a26d37e9096a84188a9cc1a1fb51a2079` |

The stored hashes match the uploads. The original three 1.13 ELF headers identify little-endian x86-64 PIE executables. The 1.15 files contain banners identifying `Kstuff Lite 1.15-dr-test3` and `Kstuff Lite 1.15-dr-test6`, with credits to Echostretch, Drakmor, ArkSama and Fuuko. These embedded credits do not verify authorship or source provenance. Upstream source, license and release dates remain unverified. The updater rehashes the local files and the catalog points to this host's Pages mirror.

The payload-wide `4.` filter comes from the user's report about 1.13 test6 on 4.xx. That build's PPR diagnostics mention missing firmware 12+ support for those patches. Both test8 variants and both 1.15 builds still lack hardware verification, including on 4.xx. The user expects the new builds to target 4.xx; this is not a successful test. The word `stable` in the uploaded filename does not establish stability, so both 1.15 builds remain marked as prereleases.

## WebKit Autoloader and kstuff-ng release selection

`webkit-autoloader` imports only `webkit-autoloader-installer_v*.elf` from [itsPLK/ps5-webkit-autoloader](https://github.com/itsPLK/ps5-webkit-autoloader/releases). The `.py` and `.exe` files are PC installer-host tools and are not console payloads. Version 0.8.4 is the initial imported release. Upstream documents a one-time installation on an already jailbroken PS5: the ELF caches the autoloader page, creates the homescreen app and exits. Reboot once, then launch the app. Keep this installer out of routine Quick Launch sequences. Its own app/cache and payload autoload settings are separate from UMTX2's optional offline cache and Quick Launch settings.

`kstuff-ng` imports only `kstuff.elf` from [EchoStretch/kstuff-ng](https://github.com/EchoStretch/kstuff-ng/releases), initially version 1.02. The release calls it Beta even though GitHub sets `prerelease: false`; the host title retains that warning. The source detects an already loaded kstuff, so use one kstuff variant per session rather than stacking variants. The source contains 14.xx tables, but this entry stops at the release-declared 13.60 upper bound.

Both GitHub entries retain one release (`maxVersions: 1`) and follow future matching releases that GitHub does not mark as prereleases (`includePrereleases: false`). They do not import every older release or remain permanently pinned to the initial version. The `kstuff-fpkg-test` default is unchanged. Quick Launch now defaults to kstuff-ng followed by ShadowMountPlus; existing saved sequences stay intact. Both projects publish GPL-3.0 licenses; retain their upstream source and license links.

The initial release assets publish these SHA-256 digests:

| Upstream asset | Bytes | SHA-256 |
| --- | ---: | --- |
| `webkit-autoloader-installer_v0.8.4.elf` | 1,885,440 | `6224b1d4e221b3dcae1f198883ee998f16c824e518112e64189c5d1d376ed8d6` |
| `kstuff.elf` (kstuff-ng v1.02) | 2,020,776 | `8c98e80dd2d8f36aadec31cfffc6cd11ca461e8fe5d12c14c4fc8d352d881b3c` |

## Vice Suite release and placement

`vice-suite` tracks stable releases from [voidgrain/vice-suite](https://github.com/voidgrain/vice-suite), retaining the latest version. Its first imported release is v1.4.1. The selected `ViceSuiteAutoLoader.elf` is the upstream-recommended resident loader; the one-shot `ViceSuiteLoader.elf` and raw embedded `vice_suite.elf` are explicitly excluded, including from the updater's fallback selection. The raw menu is already embedded in the loader. The host, Payload Manager catalog and default offline cache include the auto-loader.

Vice Suite is fourth in the default list and first in the GTA group, followed by GrandTheftMenu, PS5 MVFG, GTA VI FPS Unlocker, VI-Patch and LeonidaLoader. Existing saved orders take precedence. Settings → Reset payload order restores the maintained placement. The default Quick Launch sequence excludes these game-specific entries.

The v1.4.1 ELF is 756,264 bytes, SHA-256 `6cb56b92cd48b50eabdf87486fd0a4b5f9bca982846aaeed2f7952d7f910c85a`, matching GitHub's asset digest. It is distributed unchanged. Vice Suite is by [voidgrain](https://github.com/voidgrain/vice-suite), built on [XeMo's basic-menu-src](https://github.com/insertwhatever/basic-menu-src). Its [CC BY-NC-SA 4.0 license](https://github.com/voidgrain/vice-suite/blob/v1.4.1/LICENSE) and both attributions are retained alongside the binary in [LICENSE](../document/en/ps5/payloads/vice-suite/LICENSE) and [ATTRIBUTION.md](../document/en/ps5/payloads/vice-suite/ATTRIBUTION.md).

The [tagged README](https://github.com/voidgrain/vice-suite/blob/v1.4.1/README.md#quick-install) requires GTA VI `PPSA38500` version `01.002.001`, etaHEN and a matching ps5debug-NG build on port 744. Its documented installation uses etaHEN Toolbox. The host exposes the standard ELF-loader route on port 9021; this is a transport integration, not hardware verification or a claim that kstuff alone meets the requirements. Load the resident loader before the game. The menu opens with R3 + D-Pad Right, and Quick GPS uses R3 + D-Pad Left. Upstream restricts use to offline Story Mode and locks cheats when PSN is signed in.

The release advertises `FW 4.xx–13.60+`; the README reports only FW 13.40 as live-verified. Maintained major-family filters cover 4.xx through 13.xx from that claim, without inferring an exact tested matrix or support for later major versions. Hardware behavior on the user's 4.xx console remains unverified here. The payload changes controller/display hooks and several game patches. Avoiding overlapping menus or patches is a precaution based on those shared functions; upstream does not provide a named compatibility matrix for LeonidaLoader, MVFG or VI-Patch.

## GrandTheftMenu for PS5

The [v0.8.2 release](https://github.com/APOTHEKKER/GrandTheftMenu/releases/tag/v0.8.2) recommends `GTM_Loader.elf` for PS5. The unmodified file is 25,893,112 bytes. Its SHA-256 matches GitHub's asset digest, `67807b875880bd1415f8b3d2b3d2077622d975387ff0f7041b31c74ebb101046`.

The author publishes PC and PS5 builds in the same repository. With `sourcePatternOnly: true`, the updater keeps the newest stable release with the exact PS5 loader filename. It skips PC-only releases, the separate `GTM.elf` menu and ZIP archives. The browser host and optional offline cache use the local file. Payload Manager uses the official release URL and the same checksum.

The [installation guide](https://github.com/APOTHEKKER/GrandTheftMenu/blob/v0.8.2/docs/INSTALLATION.md) specifies GTA VI Story Mode on PS5 or PS5 Pro, title ID `PPSA38500`, version `01.002.001`. It gives no numeric firmware range. The loader includes a modified copy of ViceTuner 2.2.0. Avoid running the standalone GTA VI FPS Unlocker alongside it because they control the same settings. This is a precaution. Upstream provides no compatibility matrix for other menus or game patches.

The [credits](https://github.com/APOTHEKKER/GrandTheftMenu/blob/v0.8.2/CREDITS.md) identify individual component licenses. The overall PS5 menu license is unspecified. See the [attribution and ViceTuner source links](../document/en/ps5/payloads/grand-theft-menu/ATTRIBUTION.md).

## PS5 MVFG resident launcher

`ps5-mvfg` tracks stable GitHub releases from [Swordpdf/ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg), retaining one version. The exact asset pattern selects `auto-mvfg120.elf`, the [v0.9 release's recommended launcher](https://github.com/Swordpdf/ps5-mvfg/releases/tag/v0.9) for both PS5 and PS5 Pro. It excludes the one-launch `mvfg120.elf`, diagnostic `fwprobe.elf`, obsolete base-console builds and ZIP fallback. The host, Payload Manager catalog and default-payload offline cache include the launcher. This optional game-specific payload is not included in the default Quick Launch sequence.

The v0.9 asset is 23,009,112 bytes, SHA-256 `b951778e8807ce9f00bb077ce418446aa9c10b4f4e3f8f6ddc8b99704ecd514e`, matching the release asset digest and published checksum. Upstream identifies the project as GPL-3.0-or-later and links its [license](https://github.com/Swordpdf/ps5-mvfg/blob/v0.9/LICENSE).

The browser host grows its staging buffer to the downloaded file's byte length before copying it, then reuses that capacity. The former fixed 16 MiB buffer threw a JavaScript `RangeError` for this 23,009,112-byte file before sending it to port 9021. Host regressions stage the actual ELF and verify complete transfers across partial socket writes, larger files, smaller subsequent loads and recovery after fetch/allocation failures. These checks do not execute the payload on a PS5.

The pinned README requires kstuff, an ELF loader on port 9021, game version 01.002.001 and the user's own Lossless Scaling 3.2.2.0 `Lossless.dll` at `/data/ps5-lsfg/Lossless.dll`. The [launcher source](https://github.com/Swordpdf/ps5-mvfg/blob/v0.9/native/auto/ps5fg_auto.c#L39) hard-codes `TITLE_ID "PPSA38500"`; other title IDs in the bundled XML do not broaden the launcher's target. The release specifies a 7,521,280-byte DLL and states `the file checks for it even when you use MOTION or FSR3`. That proprietary dependency is not bundled. Close the game before loading the resident launcher; it catches subsequent launches until reboot. Open its menu with L1 + R1 + touchpad. Start ShadowMount+ first if the game cannot reach `/data` and produces no logs in `/data/ps5-framegen-logs/`.

The README reports base PS5 testing on 4.03, 4.50 and 4.51 among other firmware versions. The release distinguishes those broader reports from testing the exact v0.9 file: Pro 13.00 was tested, while base-console testers ran V0.9 TEST builds on 11.60, 12.02 and 13.60; `This exact file was not run on a base PS5.` The [firmware source](https://github.com/Swordpdf/ps5-mvfg/blob/v0.9/native/m2r/fw_profiles.h) gives firmware without a dedicated profile the generic recipe and logs it as untested. `supportedFirmwares: []` therefore means no additional host filter, not verified universal compatibility or independent hardware testing.

The payload applies its own game patches. Avoid overlapping frame-rate, render-resolution or other game patchers; do not assume it combines safely with GTA VI FPS Unlocker, VI-Patch or Leonida's patches. The v0.9 release reports a 25-second delay after the world appears when ps5debug is running on port 744, allowing other writers to run first. This delay does not establish compatibility with every other payload.

## Uploaded LeonidaLoader builds

The host, Payload Manager catalog and optional offline cache default to the unmodified `LeonidaLoader_v0.7.1.elf` from the supplied `LeonidaMenu_v0.7.1.zip`. The host retains v0.7, v0.6 and v0.5b for existing selections and manual fallback. Older builds may need internet access. The catalog keeps the `LeonidaLoader (Beta)` name and existing prerelease policy. The changelog labels the separate SDK a public beta. Quick Launch remains unchanged.

The v0.7.1 archive is 17,957,290 bytes, SHA-256 `caae7c5712f6cf2a718ac997a325fdd674754c5ce49accae4531d84f503294b5`. The ELF is 35,256,624 bytes, SHA-256 `c9742632003c7fa05a2c5fd17c2bd7265b35b3653144b91c15c639babd41abbc`. The [Lua and Luau notices](../document/en/ps5/payloads/leonida-loader/0.7.1/LUA_LICENSES.txt) accompany the loader and cover those components. The optional PC server and translation template remain outside the catalog.

The supplied `README.txt` specifies GTA VI Story Mode 01.002.001 and Loader 1.9. It recommends backing up your story save and closing GTA VI completely before upgrading from v0.7. Existing settings and translations can stay in place.

According to `CHANGELOG.txt`, v0.7.1 adds support for up to 16 simultaneous Lua or Luau mods, an animated theme, hunger and thirst meters, and teleporting with attached trailers. It removes **Give all weapons** after reports that the option could block early story progress. Fixes cover body reset, gym stamina, controller icons and VI2GETHER minimap movement.

The [author site](https://goodfeelings.cc/leonida) describes support for firmware 3.00 through 13.60 where ps5debug-NG works. The authors report testing on 11.40 and 13.42. The v0.7.1 README provides no firmware test results for this particular upload. No firmware filter was added. Hardware behavior on 4.xx remains unverified.

### Retained builds

The v0.7 archive is 13,130,650 bytes, SHA-256 `04253b20ae95527678a1655f8ad90d24fdf7ca703f214f3022b9ebc25ed3226e`. The ELF is 26,195,720 bytes, SHA-256 `8a7cc4e7c699fc5e37c3a34ff84a8e329d000f04d2433672d8604b1e12a035b9`. The archive's `README.txt` identifies this as the only required console file and says “Game 01.002.001. Loader 1.9.” The PC companion, scripts and translation template are outside the catalog.

The v0.7 `CHANGELOG.txt` describes changes since v0.6. Experimental VI2GETHER replaces ViceOnline and supports up to eight players in private sessions. Other additions include a face editor, outfit previews, a 100-car garage, nearby character, vehicle and object inspectors, and eight personal radio stations. Existing garage slots stay in bank 1. As documented in `XML_COMMUNITY.md`, numbered slots keep handling settings, while new vehicle XML exports save appearance and omit handling and performance upgrades. The README recommends backing up saves because Mission Replay and some inventory changes can affect story progress.

The v0.6 archive is 6,164,072 bytes, SHA-256 `b745d575967c32ce6d214258b2cbd7a92f124f19c54684495566b8fd801c4ba0`. Its ELF is 15,808,504 bytes, SHA-256 `c4024da2a8e6e1958fb61c83de31e1427ddce7d9740f81f20db515cd6a8dccf0`. The ELF header identifies an x86-64 FreeBSD PIE with debug information. Embedded strings distinguish `LEONIDA_VERSION=v0.6` from the loader banner `LeonidaLoader 1.9`; the catalog follows the uploaded menu version.

The v0.6 archive's `README.txt` states `Game 01.002.001. Tested on firmware 11.40 and 13.42. Loader 1.9.` and describes the ELF as `the menu. This is the only file the PS5 needs`. These are claims from the supplied archive, not independent hardware tests. Its language template and documentation are optional. The bundled PC `LeonidaWebServer` is needed only for the in-game phone's web browser feature; it is not a PS5 payload and is not included in the payload catalog.

The v0.6 binary contains these diagnostics:

- `wrong debugger "%.60s". Needs ps5debug-NG 1.3 or newer.`
- `the debugger on port 744 is not ps5debug-NG (no version answer). Load ps5debug-NG 1.3+.`
- `GTA VI %s is not supported, nothing was changed. This menu works only on game version 01.002.001.`
- `waiting for ps5debug... Load ps5debug-NG (port 744): the loader goes on by itself. No "loaded!" from NG = it did not start (check kstuff / payload loader).`

It expects title `PPSA38500`, but another diagnostic allows a different title when build bytes match. This is not treated as a strict title-only allowlist. Debugger port 744 is separate from the host's ELF injection port 9021. The archive instructs loading from the home or title screen before story mode for the Close game fix. Its changelog reports that v0.6 waits for ps5debug, migrates older `/data/leonida` files automatically and adds an experimental ViceOnline feature. The archive warns that Mission Replay and save-changing inventory options modify story data and recommends backing up the save first.

The retained v0.5b upload is 9,913,616 bytes, SHA-256 `7e9e78eef279ffd912852583ba4f0bc6176b4fad316f711b807663427a871338`, with embedded `LEONIDA_VERSION=v0.5b` and loader banner `LeonidaLoader 1.8`. Its binary is unchanged and is no longer included in the default-payload offline cache.

The [author site](https://goodfeelings.cc/leonida) directs users to Discord for releases and changelogs. No independent publisher checksum or payload license was verified for these uploads. The catalog keeps the license as Unknown and leaves the author and project fields unset. Future updates require a supplied or independently verified build. The separate OpenLeonidaLoader reconstruction is unrelated to these uploads.

## Maintaining the rules

1. Check the actual default release’s documentation/source. Update the YAML and this report with evidence and dependencies; avoid converting a single tested version into an exclusive allowlist.
2. With PyYAML and requests installed, refresh existing local metadata and generated maps without downloading releases:
   ```sh
   python3 .github/scripts/update_payloads.py --compatibility-only
   ```
   This preserves binary versions/hashes and refuses missing metadata or orphaned payload directories. For a new payload, import its binaries/metadata through the regular release updater first.
3. Regenerate the offline cache and run all checks:
   ```sh
   python3 appcache_manifest_generator.py -d document/en/ps5
   npm test
   ```
4. Publish the updated site through the repository’s normal deployment process. Opted-in clients must let the offline cache update and then reload. Refresh only checks for changes; it does not replace the running map or clear AppCache.

The automated firmware regressions exercise the real generator/filter/fingerprint code, all retained map/metadata rules, exact and major matching, stable-release and asset policies, and offline rebuilding. No existing binary or version was changed during the audit.
