# Toddy

**An independent Windows x64 build of the Xbox Series compatibility layer, based on Vodka v0.7.1.**

Toddy targets smoother frame delivery on the **Series X profile**. It reduces repeated CPU work in Direct3D 12 command recording, texture streaming and ray tracing while keeping the selected graphics profile intact. For players testing mouse responsiveness, it also includes experimental Reflex 2 Frame Warp controls.

[Changes from Vodka](#what-changed-from-vodka-v071) · [Build on Windows](#build-on-windows) · [Test performance](#how-to-compare-builds) · [Report an issue](https://github.com/borxR/Toddy/issues)

> **Source build.** Supply your own legally obtained game files. This repository contains no game data, saves or proprietary runtime DLLs. Toddy is independent of the game's developer and publisher.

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
| Camera response | Extends Vodka's existing Frame Warp support with Build 12, adjustable draw ahead, reach and optional TrueKeys input. | Lets players tune camera response independently of rendered FPS. |
| Launcher | Adds translations across 12 locales for the new controls and 5× / 6× frame generation labels. | Keeps settings readable across languages. Available ratios depend on hardware and runtime support. |

## Build on Windows

Use Windows 10 or 11 x64, an AVX2-capable x86-64-v3 CPU and a Direct3D 12 GPU supporting Shader Model 6.6, enhanced barriers, Resource Binding Tier 3 and 32-lane waves. Hardware ray tracing requires DXR. Radeon support is experimental.

Install Git, Rust through rustup, Visual Studio C++ x64 Build Tools with the Windows SDK, an x64 DirectX Shader Compiler, Node.js 24, pnpm 11 and WebView2. Run these commands in PowerShell.

```powershell
git clone https://github.com/borxR/Toddy.git
cd Toddy
.\scripts\check.ps1
.\scripts\build-release.ps1 -SkipInstaller
```

1. Extract the portable ZIP from `dist` to a separate writable directory. Keep `vodka.exe`, `vodka-launcher.exe` and `shader-replace` together. The executable names are inherited for compatibility.
2. For isolated launcher settings, create an empty `vodka-portable.txt` beside the launcher before first use. Back up existing saves and settings.
3. Open `vodka-launcher.exe`, select your game folder and install the required components under **Runtimes**. Prepare shaders before measuring gameplay.
4. Update Toddy by rebuilding from this repository. The inherited launcher's update and rollback options target Vodka releases and may replace your Toddy build.

See the [original Vodka guide](VODKA-README.md) for controller setup, troubleshooting and upstream credits. Its release downloads, benchmarks and support channels refer to Vodka.

## Trying Reflex 2 Frame Warp

Start with Frame Warp and frame generation off. On supported NVIDIA setups, place a compatible, signed `nvngx_latewarp.dll` in the `dlss` folder next to the executable. Open **F10 → Picture → Reflex 2 Frame Warp**. Leave TrueKeys off unless you use that input integration.

Try a slow camera pan, then a quick turn. Change draw ahead and reach one at a time. Watch the edges of the screen and the HUD for smearing. Test DLSS frame generation separately before combining the two experimental paths. Frame Warp targets the apparent delay between input and camera movement. It does not increase the game simulation rate.

## How to compare builds

The combined source passed **1,349 Rust tests** across four suites and **83 launcher tests** on Windows. The release runtime and launcher both compiled. These checks establish build and test status. A controlled gameplay comparison with stock Vodka is still pending.

For a repeatable comparison, use the same save, route, profile, resolution, driver and frame cap. Warm both shader caches and run the same route three times per build. Start with generated frames disabled.

| Record | Include |
| --- | --- |
| System | CPU, GPU, VRAM, RAM, driver and Windows version |
| Settings | Commit, Series X or S, resolution, upscaler, ray tracing, Frame Warp and frame generation |
| Results | Median rendered FPS, 1% low FPS, 99th percentile frame time, peak VRAM and visible artifacts |

Report generated display FPS separately. Include a short, redacted log excerpt with any [bug report](https://github.com/borxR/Toddy/issues).

## License and credits

Toddy is maintained by **borxR** under [GPL-3.0-or-later](LICENSE). Thanks to **skuza and the Vodka contributors**, the original compatibility layer authors, **tomk134** for Frame Warp Build 12, and everyone credited in the [upstream acknowledgements](VODKA-README.md#license-and-credits). Third-party notices remain in the source tree. Binary distributions must include access to the matching complete source, including build scripts, launcher code and shaders.
