# batatui 🦇

A [Blood](https://github.com/anomalyco/blood) library for cooking up terminal user interfaces.

> [!NOTE]
> Batatui is an experimental port of [Ratatui](https://github.com/ratatui/ratatui) from Rust to Blood.
> We’re keeping the two implementations close so we can test them side by side.
> If Blood’s verification tools uncover a bug or a benchmark suggests a speedup, we’ll check whether the same fix helps Ratatui.

![Batatui demo2 with the Count’s blood pudding recipe, castle inbox, traceroute and Halloween forecast for Transylvania](examples/demo2.gif)

## Try it

Run from the project root with Blood 0.0.19 and a UTF-8 terminal.

```sh
blood run             # 17 widget examples
blood run -- apps     # 32 apps
blood run -- app demo2
```

**Tab** switches galleries, **↑/↓** selects, **Enter** opens and **Esc** goes back.

## More demos

Run any example with `blood run -- app <name>`. Each name links to its [VHS tape](examples/vhs).

|                                                                    Dashboards and charts                                                                    |                                                                     Interactive widgets                                                                     |
| :---------------------------------------------------------------------------------------------------------------------------------------------------------: | :---------------------------------------------------------------------------------------------------------------------------------------------------------: |
|                  ![Dashboard cycling through live charts, server routes and colors](examples/demo.gif)<br>[`demo`](examples/vhs/demo.tape)                  |                     ![Moving between contacts and changing the table palette](examples/table.gif)<br>[`table`](examples/vhs/table.tape)                     |
| ![Rotating a 3D volatility surface and switching palettes](examples/volatility-surface.gif)<br>[`volatility-surface`](examples/vhs/volatility-surface.tape) | ![Editing constraints and spacing across seven layouts](examples/constraint-explorer.gif)<br>[`constraint-explorer`](examples/vhs/constraint-explorer.tape) |
|                      ![Live signals alongside bar, line and scatter charts](examples/chart.gif)<br>[`chart`](examples/vhs/chart.tape)                       |                 ![Four progress gauges comparing percentages, ratios and Unicode](examples/gauge.gif)<br>[`gauge`](examples/vhs/gauge.tape)                 |

[App controls](APPS.md) · [Use the library](CONTRIBUTING.md#use-it-in-your-own-blood-package) · [Contributing](CONTRIBUTING.md) · [Benchmarks](REPORT.md) · [MIT license](LICENSE)
