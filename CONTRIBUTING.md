# Contributing to Term1zz

Term1zz is built as a Blood workspace containing `app/` (`term1zz`) and `batatui/` (`orhun/batatui`).

## Architecture

- `app/src/main.blood`: CLI argument parsing, dotfiles dir resolution, batch runner, headless `--plain`/`--ansi` renderer, and TUI launch.
- `app/src/distro.blood`: OS, architecture (`std.os.host_cpu()`), `os-release`, package manager, Homebrew path, and typed `Escalator` detection (`std.os.current_euid()` for real root detection).
- `app/src/registry.blood`: Tool catalog (7 categories, 49 items: 45 tools and 4 themes) using a flat zero-allocation `PackageMap` struct.
- `app/src/configs.blood`: Blood-native dotfile engine (`state.tsv` atomic ledger, rice-safe `KEEP`, managed theme-override `UPDATE`, recursive backup + `manifest.tsv`, `--status`, `--unlink`, `--restore`). Zero GNU stow dependency.
- `app/src/runner.blood`: Single-pass plan deduplication with active theme precedence, `ConfigCounts`, fallback script gating, warning reporting, and execution.
- `app/src/tui.blood`: Responsive `batatui` application with Catppuccin Mocha, Everforest Dark, Tokyo Night, and Blood palettes.
- `app/src/term1zz_tests.blood`: Unit and real filesystem tests.
- `dotfiles/`: Curated dotfiles and 4 theme presets mirrored relative to `$HOME`.

## Adding a new tool

1. Open `app/src/registry.blood`.
2. Add an `Item` to `catalog_items()` using `PackageMap.all("name")` or a sparse `PackageMap { ... }`.
3. If the tool bundles dotfiles, set `stow_package: "mytool"` and place files under `dotfiles/mytool/`.

## Checks before finishing

```sh
blood check app --all-errors
blood lint app
blood test app/src/term1zz_tests.blood
blood build term1zz.main -o ./term1zz
./term1zz --batch --dry-run
sh -n scripts/install.sh setup.sh
```
