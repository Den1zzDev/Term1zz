# Contributing to Batatui

## Source layout

[The package manifest](package.blood) points Blood at [src/](src).
Run commands from the repository root. All sources share the `batatui` namespace.

| Directory | Contents |
| --- | --- |
| [src/](src) | Core types, layout, terminal, gallery and widget examples |
| [src/widgets/](src/widgets) | Widgets, selection state and drawing symbols |
| [src/apps/](src/apps) | Interactive apps and their sample data |
| [src/data/](src/data) | Generated pixel tables and world coordinates |
| [examples/vhs/](examples/vhs) | Recording scripts |
| [tools/](tools) | Test drivers and data generators |

## Run the examples

Tested with [Blood](https://github.com/anomalyco/blood) 0.0.19 on Linux.
Use a UTF-8 terminal with a font that supports box drawing, Braille, block
elements and emoji. Only the interactive GitHub app needs `curl`.

```sh
cd ~/batatui
blood run
```

Press Tab to switch between widgets and apps, or start in the [apps gallery](APPS.md)
with `blood run -- apps`. Use ↑ and ↓ or `k` and `j` to select an example.
Press Enter or → to open it.
Press Escape or `q` to go back, then again to quit. In an editor, press
Escape to leave the field first. To launch a single example, pass its name after `--`.

```sh
blood run -- app demo2
blood run -- app table
blood run -- table
blood run -- logo small
blood build
./batatui chart
```

Use `app` to disambiguate shared names such as `table` and `chart`. See the
[apps guide](APPS.md) for controls and headless examples.

| Widget example | What to try |
| --- | --- |
| `barchart` | Compare vertical and horizontal bars. |
| `barchart-grouped` | Inspect group labels and value formatting. |
| `block` | Compare border and title styles. |
| `calendar` | View the current UTC month alongside a styled month. |
| `canvas` | Inspect the layered Braille world map and geometry. |
| `chart` | Resize to see how axes, datasets and legends adapt. |
| `collapsed-borders` | Use the arrow keys to select a pane. |
| `gauge` | Compare solid and line gauges. |
| `line-gauge` | Press Space to pause or resume and `r` to reset. |
| `list` | Select a row with ↑/↓ or `k`/`j`. |
| `logo` | Run with `tiny` or `small` for the bat icon or the larger wordmark. |
| `paragraph` | Resize to try wrapping, alignment and styled spans. |
| `scrollbar` | Scroll in both directions with arrows or `hjkl`. |
| `shadow` | Compare overlay, block, symbol and dimmed shadows. |
| `sparkline` | Watch the moving sine wave. |
| `table` | Move with arrows or `hjkl`. Use `g` and `G` for the first and last rows. |
| `tabs` | Select tabs with ←/→ or `h`/`l`. |

### Headless rendering

```sh
./batatui --plain block 60 8
./batatui --plain table 80 24 1 2
./batatui --cells sparkline 80 24 15
```

The optional numbers are width, height, state and column. The default is
`80 24 0 0`. State selects a zero-based row, tab, pane, scroll position,
progress column or animation frame. For the logo, state 1 selects the small
size. The last number controls the table column or horizontal scroll position.
`--cells` emits one tab-separated record per cell in row-major order with
the symbol, foreground, background, modifier bits and underline color.
With no TTY, a named example defaults to plain output.

## Use it in your own Blood package

Put this package and your application in the same Blood workspace. For
example, a workspace with sibling directories `app/` and `batatui/`
can use the following files. The dependency declares `allow_ffi` for the
standard library's POSIX terminal polling calls.

`workspace.blood`

```blood
Workspace { members: ["app", "batatui"] }
```

`app/package.blood`

```blood
Package {
    name: "app"
    entry: "app.main"
    deps: [Dep { name: "batatui", allow_ffi: true }]
}
```

`app/main.blood`

```blood
namespace app
pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let area = batatui.rect(0,0,15,3)
    let f = batatui.Terminal {}.frame(area)
    let w = batatui.Bordered {
        block: batatui.Block { title: "Test" }
        content: "Hello"
    }
    f.render_widget(w,area)
    std.sys.Stdio.write_out(f.buffer.plain())?
}
```

Run `blood run app.main` from the workspace root. The external package test
in [tools/consumer_test.sh](tools/consumer_test.sh) exercises this API.

```text
┌Test─────────┐
│Hello        │
└─────────────┘
```

### Library guide

- [Core](src/core.blood) provides rectangles, cell styles, grapheme-aware writes,
  clipping and buffer diffs. [Text](src/text.blood) provides spans, lines, styled
  text and paragraphs with measurement, wrapping and scrolling.
- [Layout](src/layout.blood) splits rectangles along either axis using length,
  percentage, ratio, min, max and fill constraints. It supports margins,
  positive spacing, negative overlap, seven flex modes and spacer rectangles.
- [Widget](src/widget.blood) and `StatefulWidget` let applications implement
  custom renderers. `Frame.render_widget` and `Frame.render_stateful_widget`
  compose them. Keep `Selection` or `ScrollbarState` between frames.
  `Bordered` decorates a widget and gives its content the inner area.
- [Canvas](src/widgets/canvas.blood) provides a drawing context and a `Shape` trait.
  Use `CanvasWidget` to compose scenes with other widgets. [Chart](src/widgets/chart.blood)
  supports scatter, line, bar and area datasets.
- [Terminal](src/terminal.blood) and [backends](src/backend.blood) support fullscreen,
  inline and fixed viewports. `Terminal.draw` accepts a custom `Backend`.
  `TestBackend` retains a screen, cursor and scrollback for assertions.
- For an interactive application, implement [Application](src/event.blood) and
  call `run_app`. The [gallery](src/gallery.blood) shows how to handle keys, resize
  and ticks. `Options` also enables mouse, focus and bracketed paste events.

## Record the demos

The [VHS tapes](examples/vhs) follow [Ratatui’s examples](https://github.com/ratatui/ratatui/tree/ratatui-v0.30.2/examples/vhs).
Install [VHS](https://github.com/charmbracelet/vhs), Chromium, ttyd, FFmpeg and
DejaVu Sans Mono. Run from the repository root so the tape can launch the
compiled binary without capturing a build.

```sh
blood build
vhs validate 'examples/vhs/*.tape'
vhs examples/vhs/demo2.tape
```

Substitute any app name from the [README gallery](README.md#more-demos)
for `demo2` to record that app. Review `examples/<name>.gif` and commit
it with the matching tape. The [demo2 tape](examples/vhs/demo2.tape) also
takes a screenshot of each tab.
The `demo2-social.tape` and `demo2-destroy.tape` variants write a 1280×640
social preview and the melting animation. These extra outputs stay local in
`examples/vhs/`.

## Theme and artwork

[theme.blood](src/theme.blood) defines the application palette. Widgets used by
library consumers inherit their caller's colors. Keep named colors, RGB
swatches and data palettes accurate when changing app styling.

[mascot.blood](src/widgets/mascot.blood) mirrors the left half of a 32×32 pixel bat.
Each terminal cell holds two vertical pixels. The two logo sizes live in
[examples.blood](src/examples.blood) and the large melting wordmark lives in
[demo2_data.blood](src/apps/demo2_data.blood).

## Verify the port

The first three commands only need Blood. The terminal and consumer tests also use Python 3 and a POSIX shell.

```sh
blood check
blood test
blood build
python3 tools/terminal_test.py
python3 tools/apps_test.py
sh tools/consumer_test.sh
```

The last three commands exercise the compiled program through a Linux
pseudo-terminal and build a separate local Blood package. For the complete
comparison, install Python 3.12+, Git and a Rust toolchain compatible with
the tag. Supply a local Ratatui repository containing `ratatui-v0.30.2`.

```sh
# Skip cloning if ~/ratatui already contains the tag.
git clone --branch ratatui-v0.30.2 --depth 1 https://github.com/ratatui/ratatui ~/ratatui
python3 tools/verify.py ~/ratatui
```

[reference.py](tools/reference.py) checks the tag against commit
`e665c36cb14752a61cd777fbd06dbef8474f2add`, extracts that revision under
`.work/`, and calls each original Rust renderer through Ratatui's test
backend. Cargo may need network access on the first run. Subsequent
`python3 tools/verify.py` runs reuse the local reference. No checkout or
changes are made in the supplied repository.

The suite checks 2,229 widget frames against Ratatui with the Batatui
wordmark substituted in the logo example. It also checks 754 layout cases,
45 terminal scenarios, the Blood tests and an external consumer package.

For the 352 app frames, [the driver](tools/app_reference.py) supplies matching
labels and sample inputs. For demo2 it also draws the same route history and
Halloween forecast layout with the tagged Rust widgets. [The comparison](tools/compare_apps.py) checks
symbols, modifiers and underlines against Rust. The custom About and release
screens use Batatui snapshots. Full cell fingerprints cover the artwork and
colors of 46 representative frames. The calendar explorer uses today’s date
and is excluded from the fingerprints.

After an intentional visual change, inspect the affected frames and run
`python3 tools/theme_snapshots.py` to refresh [the fingerprints](tools/theme_snapshots.json).
Review the changed cases before committing. To investigate a layout, compare
the same dimensions and state in both renderers.

```sh
python3 tools/compare_apps.py demo2 --size 81x18 --state 2 --column 3
python3 tools/compare.py table --size 80x24 --state 1,2
python3 tools/compare.py table --size 80x24 --state 1,2 --view reference
python3 tools/compare.py table --size 80x24 --state 1,2 --view blood
```

## Scope and known differences

The tagged examples guide layout and behavior. Batatui has its own theme,
mascot, wordmarks and release screen. The public API follows Blood's language
conventions. The port uses its own constraint allocator and a POSIX ANSI terminal backend.
It does not include Rust macros, the Rust constraint solver, platform-specific
Rust backend adapters or unrelated ecosystem crates. Other combinations of
constraints, unusual Unicode sequences and terminal emulators may behave
differently outside the tested cases.

At extremely small sizes such as 4×4, the original collapsed-borders example
can draw different overlapping title letters on successive runs because it
iterates a Rust hash map. The Blood example uses a stable order and draws
the selected pane last. The calendar reads the current UTC date.

The port includes Ratatui's MIT-licensed example content, symbols and map
data. See [LICENSE](LICENSE) for attribution. [tools/data.py](tools/data.py)
regenerates the world coordinates and subcell lookup tables from the extracted tag.
