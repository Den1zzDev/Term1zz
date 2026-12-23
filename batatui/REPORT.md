# Batatui vs. Ratatui

I ported Ratatui to Blood to see what a second implementation could teach us about the Rust original. When both versions produce the same frames, we can try a change in one and check whether it helps the other.

**Blood built the app from scratch in 3.03 s versus Rust’s 9.79 s** in development mode. After a one-line edit, Rust finished first at 328 ms versus 380 ms. Removing unused features from the headless Rust app brought that down to **241 ms**.

**Rust drew all six widgets faster at 80×24.** At 120×40, Blood took less time on the table, chart and canvas. Across both sizes, all 5,120 frame comparisons matched in each pass.

## Building the same example app

Each consumer draws six widget examples and two controls. The Rust build uses [Ratatui v0.30.2](https://github.com/ratatui/ratatui/tree/ratatui-v0.30.2) with its default features. The Blood build imports the local Batatui package. These are the build costs of two different dependency graphs.

| Build | Clean, s | One-line edit, ms | No change, ms |
|---|---:|---:|---:|
| Blood dev | 3.03 (2.89–3.27) | 380 (375–387) | 13 (13–13) |
| Rust dev | 9.79 (9.58–9.86) | 328 (287–338) | 91 (88–97) |
| Rust dev, debug info off | 9.11 (9.08–9.18) | 273 (250–308) | 90 (87–99) |
| Rust dev, headless features | 8.23 (8.19–8.29) | 241 (240–246) | 77 (75–79) |
| Blood release | 4.79 (4.65–4.83) | 692 (691–702) | 13 (12–14) |
| Rust release | 12.11 (11.91–12.14) | 749 (747–752) | 81 (79–81) |

I ran `blood build app.main --dev` and `cargo build` for development, then used `--release` for both.

Each number is the median of five wall-clock measurements. Parentheses give the full range. A clean run starts without Cargo’s `target/` or Blood’s workspace `.blood/`, executable or user object cache. Toolchains and dependency sources are installed, and the OS file cache stays warm. A no-op repeats the build unchanged. The edit changes `"Frame A"` to `"Frame B"` in the app, then rebuilds. The harness runs the binary to verify both labels outside the timer.

**The cache changed which compiler rebuilt the edit faster.** Deleting `.blood/` leaves compiled objects in `~/.cache/blood/objs`. With that cache available across five runs, Blood’s median dev build fell to 2.00 s and release to 2.05 s. Repeating the same dev edit took 251 ms. The main table uses a fresh home directory per Blood trial so the compiler hasn’t seen the edited app before. The isolated and shared-cache release binaries were byte-identical.

### What helped Rust?

I tested two changes independently, each against the default dev build.

- Setting `CARGO_PROFILE_DEV_DEBUG=0` cut the median edit time by 17% and the clean build by 7%. The trade-off is losing debug information.
- Dropping Crossterm, macros and the calendar widget cut the median edit time by **26%** and the clean build by **16%**. I kept standard library support, layout caching and underline colors. All six examples still matched the default build on a two-frame 80×24 check.

Here’s the equivalent dependency for a headless app using crates.io.

```toml
[dependencies]
ratatui = { version = "=0.30.2", default-features = false, features = ["std", "layout-cache", "underline-color"] }
```

This configuration works for our in-memory tests. An interactive app still needs its terminal backend. The harness uses the tagged path dependency and the same lockfile for both feature sets.

## Drawing frames

Median **µs per frame** across 24 batches. Parentheses show the middle 50% of batch averages. Lower is faster.

| Scene | Rust 80×24 | Blood 80×24 | Rust 120×40 | Blood 120×40 |
|---|---:|---:|---:|---:|
| Blank | 16.4 (16.2–16.5) | 24.7 (24.2–25.6) | 41.8 (41.2–43.0) | 62.9 (62.0–65.1) |
| Label | 16.4 (16.2–16.7) | 24.6 (24.3–25.3) | 41.2 (40.9–41.4) | 60.9 (59.6–61.7) |
| Block | 29.1 (28.9–29.2) | 36.9 (36.7–37.5) | 65.3 (65.0–65.6) | 80.5 (79.3–81.4) |
| Paragraph | 37.1 (37.0–37.4) | 44.9 (44.2–45.4) | 77.3 (77.1–77.6) | 87.3 (86.1–88.8) |
| Table | 48.8 (48.3–49.0) | 52.8 (52.5–53.4) | 103.6 (103.3–103.9) | 96.9 (95.3–98.1) |
| Chart | 69.3 (68.9–69.6) | 74.1 (73.7–75.0) | 181.1 (179.8–182.3) | 171.1 (169.5–173.4) |
| Canvas | 110.1 (109.8–110.8) | 128.5 (127.8–129.3) | 190.4 (188.9–201.6) | 185.2 (182.8–193.0) |
| Sparkline | 35.5 (35.3–35.7) | 37.9 (37.3–38.4) | 83.8 (83.4–84.4) | 89.5 (88.8–90.9) |

A blank frame includes the full draw through `TestBackend`. The label adds a single string. Block, paragraph, chart and canvas redraw the same content. The table cycles through all 15 row and column selections. The sparkline updates a sine wave each frame.

At 120×40, Blood took 6.5% less time for the table and 5.5% less for the chart. The canvas difference was smaller (2.7%) and the sample ranges overlap. I’d profile Batatui’s frame allocation and copying first. Even with nothing to draw, it cost about 50% more at both sizes.

The [Blood backend](src/backend.blood) copies the whole frame into its screen. [Ratatui’s flush](https://github.com/ratatui/ratatui/blob/ratatui-v0.30.2/ratatui-core/src/terminal/buffers.rs) compares buffers and sends changed cells. The Blood driver also constructs a Batatui `App` for each example frame. These timings include those differences. They exclude process startup, terminal emulation, ANSI output, input handling and frame pacing.

### Does generating fewer sparkline values help?

The [Rust sparkline example](https://github.com/ratatui/ratatui/blob/ratatui-v0.30.2/ratatui-widgets/examples/sparkline.rs) repeats a ten-element pattern once per column. [Batatui](src/examples.blood) produces one bar per column. At 120 columns, Rust constructs 1,200 values for 120 visible bars. [Sparkline::data](https://github.com/ratatui/ratatui/blob/ratatui-v0.30.2/ratatui-widgets/src/sparkline.rs) converts the entire input before rendering.

I changed one expression in a second copy of the Rust example, compiled into the same release binary.

```diff
-    let data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].repeat(area.width.into());
+    let data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].repeat(usize::from(area.width).div_ceil(10));
```

Both versions produced identical frames. The median fell from 35.5 to 35.1 µs at 80×24 and from 83.8 to 83.4 µs at 120×40. The interquartile ranges overlap at each size. The change removes 90% of the input values at these widths, but I wouldn’t claim a meaningful frame-time win.

## How to reproduce it

Run from the Batatui checkout on Linux with Python 3.12+, Git, Cargo, Rust and Blood on `PATH`. The Rust checkout needs the `ratatui-v0.30.2` tag. Pick an available logical CPU.

```sh
python3 tools/bench/run.py --repo ~/ratatui --cpu 2
```

The [runner](tools/bench/run.py) extracts the tagged sources into a temporary directory, keeps the Rust render functions, replaces their event loops and builds [Rust](tools/bench/main.rs) and [Blood](tools/bench/main.blood) consumers. Cargo fetches locked dependencies before timing and builds offline. Use `--quick` to smoke-test the harness. New results go to `.work/bench-results.json`. The [recorded samples](tools/bench/results.json) include build times in seconds, total nanoseconds for each timed batch and frame sequence digests.

- **Machine** — AMD Ryzen 3 PRO 7330U, 4 cores / 8 threads, Arch Linux x86-64, kernel 7.3.6-arch1-2. Builds had all eight logical CPUs available. Rendering used logical CPU 2.
- **Versions** — 2026-12-23, Batatui `7046d85`, Ratatui `e665c36c`, Blood 0.0.19 (`5e13f0cd`), rustc 1.100.1, Cargo 1.100.1.
- **Timing** — Each release process warms up for 20 draws, then times 300 draws with a monotonic clock. The harness rotates the execution order over two passes of 12 trials per case and checks the final frame after stopping each timer.
- **Correctness** — A separate untimed run compares every completed frame, including warm-ups, byte for byte on symbol, foreground, background, modifier bits and underline color. Eight scenes × two sizes × 320 frames gives 5,120 comparisons per pass. The completed frame matters here. Rust’s [buffer diff](https://github.com/ratatui/ratatui/blob/ratatui-v0.30.2/ratatui-core/src/buffer/diff.rs) can skip the covered cell of the two-column 🍴 table marker, so the two backend screens can retain different styles underneath it.

This is a local experiment on selected examples. It doesn’t establish language-wide performance, interactive latency or full feature parity. No upstream code was changed.
