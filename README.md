# Term1zz v0.3.0

Terminal environment manager and dotfile orchestrator for Linux and macOS — rewritten in [Blood](https://github.com/anomalyco/blood) with [orhun/batatui](https://github.com/orhun/batatui).

Term1zz detects your operating system, package manager, and privilege escalation tools to install modern command-line utilities, apply unified theme presets, and safely symlink dotfiles with timestamped backups.

- **~807 KiB compact native binary** (down from 5.1 MB in Go — zero GC, compile-time ownership)
- **Rice-safe by default**: existing dotfiles are **kept untouched** (`KEEP`) unless you explicitly pass `--overwrite` or press `o`, which creates timestamped backups plus a `manifest.tsv` restore map
- **Zero heap hashmaps** for package lookup (flat `PackageMap` struct, O(1) direct match)
- **45 curated tools and 4 theme presets** (`49` catalog items: `catppuccin`, `everforest`, `tokyonight`, `blood`)
- **Headless `--plain` and `--ansi` frame rendering** for scripting and CI checks

---

## Quickstart

```sh
curl -fsSL https://raw.githubusercontent.com/Den1zzDev/Term1zz/main/scripts/install.sh | sh
```

### Build from source

Requires **Blood 0.0.19+** and **Clang 16+**.

```sh
# Check, test, and lint
blood check app
blood test app/src/term1zz_tests.blood
blood lint app

# Build native binary
blood build term1zz.main -o ./term1zz

# Preview planned actions without modifying system state
./term1zz --dry-run

# Run interactive TUI
./term1zz

# Run with the Blood crimson palette
./term1zz --blood

# Run batch mode with a specific theme preset
./term1zz --batch --theme everforest --dry-run
```

### Headless preview

```sh
./term1zz --plain 100 26 0 0 0
./term1zz --ansi 100 26 5 3 0 --blood
```

Positional arguments after `--plain` / `--ansi` are `WIDTH HEIGHT [CATEGORY_INDEX [CURSOR [STATE]]]` where `STATE` is `0` (selecting), `1` (reviewing), or `2` (finished).

---

## Keybindings

| Key | Action |
| --- | --- |
| `↑` / `k`, `↓` / `j` | Move selection cursor |
| `Space` | Toggle item (exclusive selection in `[6] Theming`) |
| `m` | Cycle install mode (`[all]` tool + config, `[pkg]` package only, `[cfg]` config only) |
| `a` | Toggle all items in category (selects highlighted theme in `[6] Theming`) |
| `1` - `7` | Jump directly to category |
| `Tab` / `Shift+Tab` / `h` / `l` | Cycle through categories |
| `d` | Toggle dry-run mode |
| `o` | Toggle rice-safe (`KEEP`) vs backup-and-replace (`BACKUP`) |
| `Enter` | Review installation plan |
| `y` / `Enter` (in review) | Confirm and execute plan |
| `b` / `Esc` (in review) | Back to selection |
| `q` / `Ctrl+C` | Quit |

---

## CLI options

| Flag | Description |
| --- | --- |
| `-d`, `--dry-run` | Preview actions without installing packages or modifying dotfiles |
| `-b`, `--batch` | Run in batch mode without interactive TUI |
| `-s`, `--dotfiles-dir DIR` | Path to the `dotfiles/` directory (alias: `--stow-dir`) |
| `-t`, `--theme NAME` | Suite theme: `catppuccin`, `everforest`, `tokyonight`, or `blood` |
| `--overwrite` | Backup existing dotfiles (with `manifest.tsv`) and replace them; default keeps existing files untouched |
| `--status` | Show managed dotfile link status (`LINKED` / `MISSING` / `MODIFIED`) from `state.tsv` |
| `--unlink` | Remove only unmodified Term1zz symlinks recorded in `state.tsv` |
| `--restore DIR` | Restore backed-up dotfiles from `<DIR>/manifest.tsv` |
| `--blood` | Use the Blood crimson TUI palette (palette only; use `--theme blood` for dotfiles) |
| `--plain [W H ...]` | Render a headless plain-text frame |
| `--ansi [W H ...]` | Render a headless ANSI-colored frame |
| `-v`, `--version` | Display Term1zz version |
| `-h`, `--help` | Display help message |

---

## Supported platforms and package managers

| Platform / Distro | Package Manager | Elevation |
| --- | --- | --- |
| **macOS** (arm64 prebuilt) | Homebrew (`brew`) | None (Homebrew standard) |
| **AerynOS** | `moss` | `run0` / `sudo` |
| **Arch Linux / CachyOS** | `pacman` | `sudo` / `run0` / `doas` |
| **Fedora** | `dnf` | `sudo` / `run0` / `doas` |
| **Ubuntu / Debian** | `apt-get` | `sudo` / `run0` / `doas` |
| **Alpine Linux** | `apk` | `sudo` / `doas` |
| **openSUSE** | `zypper` | `sudo` / `run0` / `doas` |
| **Void Linux** | `xbps-install` | `sudo` / `doas` |

---

## Project layout

```text
workspace.blood              Blood workspace (app + batatui)
app/
├── package.blood            term1zz package manifest (v0.3.0)
└── src/
    ├── main.blood           CLI parser, batch mode, headless frames, TUI launcher
    ├── distro.blood         OS/arch/distro/PM/escalator detection (`std.os.host_cpu`, `Escalator` enum)
    ├── registry.blood       7 categories, 49 catalog items (45 tools, 4 themes), flat PackageMap lookup
    ├── configs.blood        Dotfile planner, theme-override updates, recursive backup, atomic ledger writes
    ├── runner.blood         Single-pass plan builder, theme precedence, execution & warning reporting
    ├── tui.blood            Batatui TUI with live theme switching and Blood palette
    └── term1zz_tests.blood  Unit & filesystem tests
batatui/                     Local copy of orhun/batatui
dotfiles/                    Curated dotfiles & 4 theme presets (Blood-native engine, zero GNU stow)
```

---

## License

[MIT](LICENSE)
