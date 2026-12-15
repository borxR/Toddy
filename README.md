<p align="center">
  <img src="docs/toddy-banner.svg" width="100%" alt="Toddy — Xbox Series compatibility layer for Windows x64">
</p>

<p align="center">
  <strong>Toddy 0.7.5</strong> · An independent Windows build focused on texture streaming, frame timing and memory use.
</p>

<p align="center">
  <a href="https://github.com/borxR/Toddy/releases/download/v0.7.5/Toddy-win64.zip"><img src="docs/toddy-win64.svg" width="42%" alt="Download Toddy 0.7.5 for Windows x64"></a>
  &nbsp;
  <a href="https://github.com/borxR/Toddy/releases/download/v0.7.5/Toddy-Zen3.zip"><img src="docs/toddy-zen3.svg" width="42%" alt="Download Toddy 0.7.5 for AMD Zen 3"></a>
</p>

<p align="center">
  <a href="https://github.com/borxR/Toddy/releases/tag/v0.7.5">Release notes</a> ·
  <a href="https://github.com/borxR/Toddy/releases/download/v0.7.5/SHA256SUMS.txt">SHA-256 checksums</a> ·
  <a href="#uma-and-low-memory">UMA guide</a> ·
  <a href="#performance">Benchmarks</a> ·
  <a href="#community-results">Share a result</a>
</p>

**Choose Windows x64 if you’re unsure.** It supports x86-64-v3 CPUs. Choose **AMD Zen 3** for processors such as the Ryzen 7 5700X3D. Both builds offer the same graphics settings. Automatic updates install the standard build, so use the Zen 3 ZIP for each upgrade if you want to keep that tuning.

## Quick start

1. Verify your ZIP against the checksums above. Extract the **entire archive** to a writable folder. Keep `Toddy.exe`, `Toddy-Launcher.exe` and `shader-replace` together.
2. Start **Toddy-Launcher.exe**, select your legally obtained game files and open **System → Get Runtimes**. The downloads exclude game files, saves and proprietary runtime DLLs.
3. Run **Prepare Shaders** once if you are coming from 0.7.1. Keep your existing cache. A complete VSH5 cache from 0.7.2–0.7.4 can be reused.
4. Start with frame generation and Frame Warp off. Check a familiar route before turning on optional features. For isolated settings, create an empty `Toddy-portable.txt` beside the launcher before first use.

## UMA and low memory

With **unified memory architecture (UMA)**, the CPU and integrated GPU use the same physical RAM. A 16 GB laptop showing 8 GB of shared GPU memory still has 16 GB total. A larger GPU allocation leaves less room for Windows, the game and shader preparation.

| Hardware | Where to start | What to watch |
| --- | --- | --- |
| Integrated GPU or handheld with shared RAM | Keep **Texture cache** on Auto. Leave both memory budgets at Default. | Available RAM and shared GPU use during a busy drive. Compatibility depends on the GPU and driver. |
| Dedicated GPU with 8 GB VRAM and 16 GB RAM | Try your preferred Series X settings. Keep the same resolution for comparisons. | Dedicated VRAM and available system RAM separately. An RTX 3070 has its own VRAM. |
| Laptop with two GPUs | Confirm that **Toddy.exe** uses the intended adapter in Task Manager. | Check the GPU engine during play before changing budgets. |

### When available memory runs low

1. **Measure first.** In Task Manager → Performance → Memory, note **Available** and **Committed** before launch and during the same route. For a reading of 22/24 GB committed, only 2 GB of commit capacity remains. Also check the GPU memory graphs.
2. **Free memory without changing the image.** Close unused browsers, captures and overlays. Let shader preparation finish. Review **System → PC recommendations** if Windows is close to its commit limit. A page file helps with commit capacity but cannot provide RAM bandwidth.
3. **Test one cache change.** If Auto retains too much, try **Texture cache = 128 MiB** and restart. This limits retained textures only. Auto already uses a 128–512 MiB range, so you might see no change. If texture reloads or stalls increase, clear the field to restore Auto.
4. **Keep the tradeoffs visible.** Leave **Stream Budget** and **Video memory limit** at Default while testing. The **DirectStorage Cache Cap** controls disk space. If memory errors persist, test frame generation off, then try a lower resolution or texture detail only if you accept the quality change.

<details>
<summary>How Toddy 0.7.5 responds to memory pressure</summary>

The runtime checks remaining Windows commit capacity and available physical memory. When either falls below 2 GiB, Toddy requests reclamation of retained pages and reduces spare upload heaps. Below 1 GiB it targets zero spare upload heaps. It leaves this low-memory state when both readings recover to at least 3 GiB. Resources in active use can still consume memory.

These thresholds govern cache trimming. They are neither minimum system requirements nor a guarantee that the Series X profile fits. A brief frame-time spike alone cannot diagnose memory pressure.

</details>

## Performance

On a **Ryzen 7 5700X3D**, Toddy used **44.5% less CPU time** for 100,000 pipeline history checks and **86.0% less** for small mip detiling. At 1080p, texture timings changed by less than 1%.

![Texture CPU timings. 64×64 detiling took 50.2% less time. 128×128 detiling was nearly unchanged.](docs/toddy-textures.svg)

![Pipeline and queue CPU timings. Synthetic scheduling took 10.8% to 17.2% less time.](docs/toddy-queues.svg)

Both implementations used Zen 3 compiler settings. Each comparison uses the median of 60 paired samples across three runs. Texture tests checked identical output. Synthetic queue tests excluded disk I/O, lock contention and decompression.

**Gameplay FPS, UMA performance and the difference between the two downloads remain unmeasured.** The charts compare CPU operations in Toddy and Vodka 0.7.5.

[All 17 comparisons](docs/Performance.md) · [Texture and pipeline data](docs/textures.csv) · [Queue data](docs/queues.csv) · [Earlier 0.7.1 results](https://github.com/borxR/Toddy/blob/09bf106e4349ce6ce2998808362622eae8760892/README.md)

## Hardware and features

| Component | Requirements and current status |
| --- | --- |
| System | Windows 10 or 11 x64 and an x86-64-v3 CPU with AVX2 |
| Graphics | Direct3D 12, enhanced barriers, Shader Model 6.6, Resource Binding Tier 3 and 32-lane waves. Hardware ray tracing requires DXR. |
| NVIDIA | Optional Reflex 2 Frame Warp Build 21. Install the Late Warp component through **Get Runtimes** and enable it under **F10 → Picture**. Check HUD edges during quick turns. |
| AMD and Intel | Radeon support is experimental. Intel graphics and UMA gameplay still need independent testing. A CPU-specific download does not change GPU requirements. |

## Community results

[Submit a benchmark](https://github.com/borxR/Toddy/issues/new?title=%5BBenchmark%5D%20Toddy%200.7.5&body=CPU%20and%20GPU%3A%0ARAM%20and%20VRAM%20or%20UMA%3A%0ABuild%20and%20driver%3A%0AProfile%2C%20resolution%2C%20upscaling%2C%20RT%20and%20frame%20cap%3A%0ARoute%20and%20three%20runs%3A%0AMedian%20FPS%2C%201%25%20low%20and%20p99%20frame%20time%3A%0ALowest%20available%20RAM%20and%20peak%20GPU%20memory%3A%0AVisual%20issues%3A) · [Browse submitted runs](https://github.com/borxR/Toddy/issues?q=is%3Aissue%20%22%5BBenchmark%5D%22%20in%3Atitle) · [Report a bug](https://github.com/borxR/Toddy/issues)

For a fair comparison, warm the shader cache, disable frame generation and repeat the same route three times. Match the save, resolution, profile, upscaler, driver and frame cap. Remove usernames and private paths from logs.

### Community leaderboard

| Comparison group | Median FPS | 1% low | Peak GPU memory | Evidence |
| --- | ---: | ---: | ---: | --- |
| Shared RAM · UMA | — | — | — | Awaiting comparable runs |
| Dedicated VRAM · Series X | — | — | — | Awaiting comparable runs |

Rank runs by 1% low within matching hardware and settings. Keep different profiles and generated frames separate.

### Roadmap

- Measure available RAM, commit capacity and texture reloads on 16 GB UMA devices.
- Compare Auto and 128 MiB texture retention on identical routes, including image quality checks.
- Compare standard and Zen 3 frame times on the same PC and track regressions before release.

## Source and credits

Both Windows builds use [commit `e7c6141b9e4d`](https://github.com/borxR/Toddy/commit/e7c6141b9e4d91d8c1cf64e4f8cd4521d734a26f). [Download the matching 0.7.5 source ZIP](https://github.com/borxR/Toddy/releases/download/v0.7.5/Toddy-source-0.7.5.zip) or check out that commit to inspect the release. If your local `v0.7.5` tag resolves to `09bf106e`, it still points to 0.7.1.

<details>
<summary>Build on Windows</summary>

Install Git, Rust via rustup, Visual Studio C++ x64 Build Tools with the Windows SDK, DXC, Node.js 24, pnpm 11 and WebView2. The packaging script requires a clean Git checkout. To build the 0.7.5 release from a fresh clone, run the following in PowerShell.

```powershell
git clone https://github.com/borxR/Toddy.git Toddy-0.7.5
Set-Location Toddy-0.7.5
git switch --detach e7c6141b9e4d91d8c1cf64e4f8cd4521d734a26f
.\scripts\check.ps1
.\scripts\build-release.ps1 -SkipInstaller
```

Local builds receive a new build timestamp. Compiler versions can affect shader hashes.

</details>

<img src="docs/toddy-logo.svg" alt="Toddy logo" width="42" align="left">

Maintained by **borxR** under [GPL-3.0-or-later](LICENSE). Based on Vodka 0.7.5. Thanks to skuza, the Vodka contributors, the original compatibility layer authors and tomk134 for Frame Warp. See the [upstream acknowledgements](VODKA-README.md) and third-party notices. Toddy is independent of the game’s developer and publisher.
