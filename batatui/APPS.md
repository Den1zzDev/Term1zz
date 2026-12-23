# Batatui apps

Run `blood run -- apps` from the project directory. Press ↑ or ↓ to select
an app and Enter to open it. Tab switches between apps and widgets.
Press `q` or Escape to go back. In a text field, Escape leaves editing mode
or cancels the form.

```sh
blood run -- app demo2
blood run -- app table
blood build
./batatui app volatility-surface
```

The `app` prefix selects the application when an example shares its name
with a widget. For example, `./batatui table` opens the grocery list and
`./batatui app table` opens the contacts browser.

## Dashboards and data

| App | What to try |
| --- | --- |
| [demo](src/apps/demo.blood) | ←/→ changes tabs. ↑/↓ selects a task. `t` toggles the chart. |
| [demo2](src/apps/demo2.blood) | Use ←/→ or Tab to visit the Count’s blood pudding recipe, inbox, route to Bran Castle and Halloween forecast. ↑/↓ selects a row, makes the bat blink or changes the chance of bats. `d` starts the melting effect. Use at least 81×18. |
| [async-github](src/apps/app_github.blood) | Scroll recent Ratatui pull requests with `j`/`k` while the terminal stays responsive. |
| [calendar-explorer](src/apps/app_widgets.blood) | Arrows move by day or week, `n`/`p` changes month and `s` cycles six styles. |
| [chart](src/apps/app_chart.blood) | Watch the moving signals and payload charts. |
| [gauge](src/apps/app_widgets.blood) | Press Enter or Space to compare four progress indicators. |
| [inline](src/apps/app_table.blood) | Watch four simulated downloads at once. Completed entries move into terminal scrollback. |
| [scrollbar](src/apps/app_widgets.blood) | Use the arrow keys to scroll vertically and horizontally. |
| [table](src/apps/app_table.blood) | Arrows select rows and columns. Shift+←/→ or `H`/`L` changes the palette. |
| [volatility-surface](src/apps/surface.blood) | Arrows rotate, `z`/`x` zooms, `p` cycles palettes, Space pauses and Ctrl-R resets time. |
| [weather](src/apps/apps.blood) | View a day of sample temperatures as colored bars. |

## Input and custom widgets

| App | What to try |
| --- | --- |
| [advanced-widget-impl](src/apps/apps.blood) | Watch the elapsed time and resize the terminal to move the green square. |
| [canvas](src/apps/app_pointer.blood) | Drag in the drawing panel, press Enter to change the marker and use arrows to move the map label. |
| [custom-widget](src/apps/app_pointer.blood) | Click a button or use ←/→ and Space. |
| [input-form](src/apps/app_input.blood) | Tab between fields. Type an age or adjust it with ↑/↓. Run directly to print the submitted JSON after Enter. |
| [mouse-drawing](src/apps/app_pointer.blood) | Click and drag to draw. Space changes the ink. |
| [popup](src/apps/apps.blood) | Press `p` to open and close the overlay. |
| [todo-list](src/apps/app_input.blood) | ↑/↓ selects, Enter toggles completion and ← clears the selection. `g`/`G` jumps to either end. |
| [user-input](src/apps/app_input.blood) | Press `e` to edit, type or paste, move with ←/→, then press Enter to save a message. Escape returns to normal mode. |
| [widget-ref-container](src/apps/apps.blood) | Inspect two bordered child widgets sharing a vertical layout. |

## Layout and styling

| App | What to try |
| --- | --- |
| [constraint-explorer](src/apps/app_layout.blood) | ←/→ selects a constraint, ↑/↓ edits it and `1`–`6` changes its type. `a` adds, `x` deletes and `+`/`-` adjusts spacing or overlap. |
| [constraints](src/apps/app_layout.blood) | ←/→ changes the constraint group. Scroll with ↑/↓ or jump with Home/End. |
| [flex](src/apps/app_layout.blood) | Browse seven flex modes with ←/→. Scroll with ↑/↓ and adjust spacing with `+`/`-`. |
| [color-explorer](src/apps/app_colors.blood) | Compare named foregrounds, backgrounds and indexed colors. |
| [colors-rgb](src/apps/app_colors.blood) | Watch the scrolling OKHSV spectrum in a true-color terminal. |
| [modifiers](src/apps/apps.blood) | Compare combinations of text attributes in your terminal. |
| [release-header](src/apps/apps.blood) | View the release artwork in its original 68×16 viewport. |

## Terminal basics

| App | What to try |
| --- | --- |
| [hello-world](src/apps/apps.blood) | Press `q` to close the greeting. |
| [hyperlink](src/apps/apps.blood) | Inspect the `https://example.com` link in an OSC 8 capable terminal. |
| [minimal](src/apps/apps.blood) | Press any key to leave the minimal greeting. |
| [panic](src/apps/apps.blood) | In standalone mode, `e` reports an error, `p` simulates a panic and `h` disables the simulated hook. Both failure paths restore the terminal and exit with status 1. |
| [tracing](src/apps/apps.blood) | Press keys or resize to inspect recent events. A standalone run writes `tracing.log` in the working directory on exit, replacing any previous file. |

## Reproduce a frame

```sh
./batatui --plain app demo2 81 18 2 3
./batatui --plain app popup 80 24 0 0 p
./batatui --cells app chart 120 40 10
```

The arguments after the name are width, height, state, column and an optional
sequence of keys. In `demo2` the first example opens the fourth message on the
third tab. The route and Transylvanian weather are fictional. The calendar in this demo always shows October 31, 2026. Headless frames use the requested size even for fixed viewports.

The GitHub client runs `curl` only when opened interactively. It makes one
unauthenticated request for public pull requests and stops the child process
on exit. Headless rendering stays idle. The automated terminal tests supply
a local response and cover malformed responses and cancellation.

To compare the [tagged examples](https://github.com/ratatui/ratatui/tree/ratatui-v0.30.2/examples/apps),
the test driver supplies matching sample contacts, weather, signal and
surface data and fixes the initial download timer. Interactive data, timing
and the random sequence of the melting effect can differ from Rust. Dates
use UTC. The inline example advances four simulated jobs on timer ticks.
The hyperlink check compares visible cells and verifies the OSC 8 URL in a
pseudo-terminal.
