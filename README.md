# Toddy

**An independent Windows x64 build of the Xbox Series compatibility layer, based on Vodka v0.7.5.**

Toddy targets smoother frame delivery on the **Series X profile**. It reduces repeated CPU work in Direct3D 12 command recording, texture streaming and ray tracing while keeping the selected graphics profile intact. For players testing mouse responsiveness, it also includes experimental Reflex 2 Frame Warp controls.

[Changes from Vodka](#what-changed-from-vodka-v071) · [Build on Windows](#build-on-windows) · [Benchmark results](#performance-vs-vodka-v075) · [Report an issue](https://github.com/borxR/Toddy/issues)

> **[Download Toddy for Windows](https://github.com/borxR/Toddy/releases/latest)** · Choose **Toddy-win64.zip** for standard x64 or **Toddy-Zen3.zip** for a Zen 3 CPU. Verify the download against **SHA256SUMS.txt** before extracting. Supply your own legally obtained game files. This repository contains no game data, saves or proprietary runtime DLLs. Toddy is independent of the game's developer and publisher.

## Upgrading to 0.7.5

Extract the complete build into its own folder, including the shader binding files under `shader-replace`. When moving from 0.7.1, keep your cache and run **Prepare Shaders** once for the VSH5 transition. A complete 0.7.2–0.7.4 VSH5 cache can be reused.

- On an 8-core, 16-thread PC the mip, detile and texture reader pools each default to two workers. With 16 GiB RAM, DirectStorage defaults to four primary workers. Toddy keeps these bounds and avoids a second queue lookup for reads that fit the staging budget.
- The ray-tracing path reuses barrier storage across a build batch while ordering overlapping result and scratch ranges. Texture uploads still use the page-offset copy fix.
- Frame Warp Build 21 replaces the older draw-ahead and TrueKeys settings. To install the optional NVIDIA 310.7 component, use **System → Get Runtimes**.
- For a Ryzen 7 5700X3D and RTX 3070 8 GB, start with the Zen 3 build, Series X profile and your existing resolution. This build makes no automatic reduction to texture quality or ray tracing. Check frame times and VRAM over the same route before changing settings.

## Performance vs Vodka v0.7.5

On a Ryzen 7 5700X3D, Toddy took **44.5% less time to check 100,000 pipeline histories** and **86.0% less time to detile small mip levels**. At 128×128 and 1080p, most differences were under 1%. These are CPU microbenchmarks. We have no measured gameplay FPS or frame pacing improvement yet.

| Workload | Vodka 0.7.5 | Toddy 0.7.5 | Time change |
|---|---:|---:|---:|
| 64×64 linear detile | 0.3262 µs | 0.1623 µs | −50.2% |
| 128×128 linear detile | 1.0656 µs | 1.0613 µs | −0.4% |
| 128×128 detile, 16-byte offset | 1.2722 µs | 1.2751 µs | +0.2% |
| 1080p linear tile | 154.0650 µs | 154.9333 µs | +0.6% |
| 1080p linear detile | 154.8433 µs | 154.8483 µs | 0.0% |
| Small mip tile | 15.4450 µs | 2.8743 µs | −81.4% |
| Small mip detile | 14.5095 µs | 2.0313 µs | −86.0% |
| 100,000 pipeline history checks | 28.10 ms | 15.59 ms | −44.5% |
| Synthetic scheduler, four queues | 112.8 ns | 99.5 ns | −11.8% |

Both implementations used Zen 3 compiler settings. Each figure is the median of 60 paired samples across three runs with alternating order. The texture tests checked identical output using shared buffers. The scheduler test used mock reads and checked request order. It excludes storage I/O, lock contention and decompression. The standard and Zen 3 downloads have not been benchmarked against each other.

[All 17 comparisons](benchmarks/075/Performance.md) · [Texture and pipeline samples](benchmarks/075/textures.csv) · [Queue samples](benchmarks/075/queues.csv)

<details>
<summary>Historical results for v0.7.1</summary>

## Performance vs Vodka v0.7.1

**Historical measurements from 0.7.1.** These CPU timings do not measure the 0.7.5 update or gameplay FPS.

On a **Ryzen 7 5700X3D**, the 128×128 linear detile at a 16-byte page offset took **17.446 µs before the fix and 1.294 µs after it** (92.6% less time). Both Toddy versions used the same memory addresses. This comparison isolates the slow case. The table below compares the fixed build with stock Vodka.

**Correction.** The earlier +186.3% result used different output buffers for each build. Allocation alignment affected the comparison. The new test shares buffers, controls page offsets and reports the 128×128 detile at four placements. For packed slices up to 64 KiB, Toddy now keeps the row loop when the destination starts 1–31 bytes ahead of the source modulo 4096. Other eligible slices still use one bulk copy.

These CPU microbenchmarks measure texture conversion and pipeline bookkeeping in isolation. **Gameplay FPS, frame pacing, VRAM use and input latency remain unmeasured in a matched comparison.** The percentages below cannot be applied to a whole frame.

| Workload | Vodka v0.7.1 | Toddy | Time change ↓ |
| --- | ---: | ---: | ---: |
| 64×64 linear · tile | 301.7 ns | 162.8 ns | -46.1% |
| 64×64 linear · detile | 328.0 ns | 165.9 ns | -49.4% |
| 128×128 linear · tile | 1.090 µs | 1.085 µs | -0.5% |
| 128×128 linear · detile | 1.087 µs | 1.080 µs | -0.6% |
| 128×128 linear · detile · 16B | 1.311 µs | 1.311 µs | +0.0% |
| 128×128 linear · detile · 32B | 1.075 µs | 1.079 µs | +0.3% |
| 128×128 linear · detile · 48B | 1.203 µs | 1.155 µs | -4.0% |
| 1920×1080 linear · tile | 155.987 µs | 156.127 µs | +0.1% |
| 1920×1080 linear · detile | 162.483 µs | 162.307 µs | -0.1% |
| 64×64 mip tail · tile | 14.145 µs | 2.925 µs | -79.3% |
| 64×64 mip tail · detile | 12.659 µs | 2.127 µs | -83.2% |
| 100k pipeline history probes | 29.08 ms | 16.27 ms | -44.0% |
| 100k quad keys | 23.05 ms | 13.65 ms | -40.8% |

Lower times are better. A negative change means less time spent. Each percentage compares the unrounded medians using `(Toddy / Vodka − 1) × 100`.

<details>
<summary>Method, raw data and reproduction steps</summary>

**Test system** — AMD Ryzen 7 5700X3D, Windows 11 Pro, Rust 1.98.1, release mode targeting Zen 3. Tested December 14, 2026.

The [benchmark](benchmark.py) compiles the texture modules and pipeline helpers from [Vodka 0585b40](https://github.com/skuza-oss/vodka/commit/0585b4086b34ce767e0e2e16274ddab240ceba9a) and [Toddy 3cc11c8](https://github.com/borxR/Toddy/commit/3cc11c831f00261e0ac9384831e4b81b195fceb7) into one executable. It checks output equality before timing, reuses buffers and alternates execution order. Each of three runs discards four warm-up rounds and records 20 paired rounds per workload. The table reports the median of 60 batch-average times per version. [Download all 840 paired samples](benchmark-results.csv).

- The baseline is stock Vodka except for the separate `previous_vs_fixed_16B` case, which uses [pre-fix Toddy](https://github.com/borxR/Toddy/commit/3eb9fdd617cb6aa40196ac714ed869315e4cb7ae). Texture buffers begin on 4 KiB boundaries unless a destination offset is shown.
- Textures use four bytes per texel. Tile converts rows to texture storage and detile reverses the operation. The mip-tail test uses level 6 of a 4096×4096 texture with 13 levels and the `SW_64KB_S` layout. Each time covers only that 64×64 level.
- Pipeline tests time a whole batch of 100,000 synthetic 32-character keys. The history test preloads every 20th variant key and every 17th base key into separate sets.
- Run from a full clone with Python 3.10+, Git, Rust and the Windows build tools. Fetch dependencies once before the offline benchmark. Each invocation produces one run.

```powershell
cargo fetch --locked
$env:RUSTFLAGS = "-C target-cpu=znver3"
1..3 | ForEach-Object { python benchmark.py > "run$_.csv" }
```

</details>

</details>

## What changed from Vodka v0.7.1

The starting point is [Vodka v0.7.1](https://github.com/skuza-oss/vodka/commit/0585b4086b34). The [combined source](https://github.com/borxR/vodka/tree/3eb9fdd617cb6aa40196ac714ed869315e4cb7ae) changes 40 files relative to that release. The table describes what changed in the code. Measured FPS and latency differences are still open questions.

| Area | What Toddy changes | Why it matters |
| --- | --- | --- |
| Texture uploads | Batches contiguous rows and small mip levels, then submits slices of the resolved copy batch. | Reduces individual copies and temporary allocations during streaming. |
| GPU memory | Checks streamed block releases against committed pages. | Guards against incorrect memory accounting when resources are released. |
| Texture barriers | Clears eligible discarded textures before shader access and checks for overlapping transitions. | Protects against reading undefined texture contents. |
| Command recording | Reuses the cached Direct3D 12 command list interface for additional operations. | Avoids repeated interface queries when recording commands. |
| Ray tracing | Keeps small address lists inline, speeds up ordered range searches and reads post-build requests once. | Cuts allocation and lookup work when preparing acceleration structures. |
| Pipeline cache | Avoids redundant disk cache copies and reuses storage for quad history lookups. | Reduces copying and temporary strings during pipeline setup. |
| Camera response | Uses Build 21 with adjustable reach and live warp status. | Lets players tune camera response independently of rendered FPS. |
| Launcher | Includes the 0.7.5 runtime installer and localized controls. | Keeps settings readable across languages. Available ratios depend on hardware and runtime support. |

## Build on Windows

Use Windows 10 or 11 x64, an AVX2-capable x86-64-v3 CPU and a Direct3D 12 GPU supporting Shader Model 6.6, enhanced barriers, Resource Binding Tier 3 and 32-lane waves. Hardware ray tracing requires DXR. Radeon support is experimental.

Install Git, Rust through rustup, Visual Studio C++ x64 Build Tools with the Windows SDK, an x64 DirectX Shader Compiler, Node.js 24, pnpm 11 and WebView2. Run these commands in PowerShell.

```powershell
git clone https://github.com/borxR/Toddy.git
cd Toddy
.\scripts\check.ps1
.\scripts\build-release.ps1 -SkipInstaller
```

1. Extract the portable ZIP from `dist` to a separate writable directory. Keep `Toddy.exe`, `Toddy-Launcher.exe` and `shader-replace` together.
2. For isolated launcher settings, create an empty `Toddy-portable.txt` beside the launcher before first use. Back up existing saves and settings.
3. Open `Toddy-Launcher.exe`, select your game folder and install the required components under **Runtimes**. Prepare shaders before measuring gameplay.
4. The launcher checks Toddy releases on GitHub. Automatic updates install the standard Windows build. To keep Zen 3 tuning, use the Zen 3 ZIP for each update.

See the [original Vodka guide](VODKA-README.md) for controller setup, troubleshooting and upstream credits. Its release downloads, benchmarks and support channels refer to Vodka.

## Trying Reflex 2 Frame Warp

Start with Frame Warp and frame generation off. On supported NVIDIA setups, place a compatible, signed `nvngx_latewarp.dll` in the `dlss` folder next to the executable. Open **F10 → Picture → Reflex 2 Frame Warp**.

Try a slow camera pan, then a quick turn. Adjust reach in small steps. Watch the edges of the screen and the HUD for smearing. Test DLSS frame generation separately before combining the two experimental paths. Frame Warp targets the apparent delay between input and camera movement. It does not increase the game simulation rate.

## How to compare builds

The earlier 0.7.1 combined source passed **1,349 Rust tests** across four suites and **83 launcher tests** on Windows. The release runtime and launcher both compiled. These checks establish build and test status. A controlled gameplay comparison with stock Vodka is still pending.

For a repeatable comparison, use the same save, route, profile, resolution, driver and frame cap. Warm both shader caches and run the same route three times per build. Start with generated frames disabled.

| Record | Include |
| --- | --- |
| System | CPU, GPU, VRAM, RAM, driver and Windows version |
| Settings | Commit, Series X or S, resolution, upscaler, ray tracing, Frame Warp and frame generation |
| Results | Median rendered FPS, 1% low FPS, 99th percentile frame time, peak VRAM and visible artifacts |

Report generated display FPS separately. Include a short, redacted log excerpt with any [bug report](https://github.com/borxR/Toddy/issues).

## License and credits

Toddy is maintained by **borxR** under [GPL-3.0-or-later](LICENSE). Thanks to **skuza and the Vodka contributors**, the original compatibility layer authors, **tomk134** for Frame Warp Build 12, and everyone credited in the [upstream acknowledgements](VODKA-README.md#license-and-credits). Third-party notices remain in the source tree. Binary distributions must include access to the matching complete source, including build scripts, launcher code and shaders.
