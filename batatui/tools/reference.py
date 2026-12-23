"""Compile the original widget render functions against the pinned Rust workspace."""
from pathlib import Path
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
TAG = "ratatui-v0.30.2"
REV = "e665c36cb14752a61cd777fbd06dbef8474f2add"
EXAMPLES = WORK / "original/ratatui-widgets/examples"
ORACLE = WORK / "oracle/target/debug/reference"
CALLS = {
    "list": "render(f, &mut ListState::default().with_selected(Some(n%4)))",
    "table": "render(f, &mut TableState::default().with_selected(Some(n%5)).with_selected_column(Some(m%3)))",
    "tabs": "render(f, n%3)",
    "scrollbar": "render(f, &mut ScrollbarState::new(100).position(n), &mut ScrollbarState::new(100).position(m))",
    "logo": "render(f, if n==1 { RatatuiLogoSize::Small } else { RatatuiLogoSize::Tiny })",
    "collapsed-borders": "render(f, [Pane::Top, Pane::Left, Pane::Right, Pane::Bottom][n%4])",
    "line-gauge": "f.render_widget(&App{progress:n as f64/f.area().width as f64,..Default::default()},f.area())",
}


def build(repo):
    work = WORK / "oracle"
    (work / "src").mkdir(parents=True, exist_ok=True)
    git = ["git", "-C", repo]
    assert subprocess.check_output(git + ["rev-parse", TAG + "^{}"], text=True).strip() == REV
    with subprocess.Popen(git + ["archive", REV], stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
            archive.extractall(WORK / "original", filter="data")
        assert proc.wait() == 0
    (work / "Cargo.toml").write_text("""[package]
name = "reference"
version = "0.1.0"
edition = "2024"
[dependencies]
ratatui = { path = "../original/ratatui" }
color-eyre = "0.6"
crossterm = "0.29"
time = "0.3"
[profile.dev]
debug = 0
""")
    modules, arms = [], []
    for path in sorted(EXAMPLES.glob("*.rs")):
        name = path.stem
        mod = name.replace("-", "_")
        src = re.sub(r"^//!.*$", "", path.read_text(), flags=re.M)
        if name == "logo":
            # Use the Batatui artwork with Ratatui's layout, styling and clipping.
            src = src.replace("frame.render_widget(RatatuiLogo::new(size), bottom);", r"""
    let wordmark = match size {
        RatatuiLogoSize::Small => "█▀▀▄ ▄▀▀▄ ▀█▀ ▄▀▀▄ ▀█▀ █  █ █\n█▀▀▄ █▀▀█  █  █▀▀█  █  █  █ █\n▀▀▀  ▀  ▀  ▀  ▀  ▀  ▀  ▀▀▀▀ ▀",
        _ => "▄▀▄▗▖▗▖▄▀▄\n▀ ▀▜██▛▀ ▀  BATATUI",
    };
    use ratatui::style::{Color, Stylize};
    frame.render_widget(ratatui::widgets::Paragraph::new(wordmark).fg(Color::Rgb(255,99,117)),bottom);
""")
        call = CALLS.get(name, "render(f)")
        modules.append(f"mod {mod} {{\n{src}\npub fn draw(f:&mut ratatui::Frame,n:usize,m:usize){{{call};}}\n}}")
        arms.append(f'"{name}" => {mod}::draw(f,n,m),')
    (work / "src/main.rs").write_text("#![allow(unused)]\n" + "\n".join(modules) + """
fn main() {
    let a:Vec<_>=std::env::args().collect();
    let mut t=ratatui::Terminal::new(ratatui::backend::TestBackend::new(
        a[2].parse().unwrap(), a[3].parse().unwrap())).unwrap();
    let n:usize=a[4].parse().unwrap();
    let m:usize=a[5].parse().unwrap();
    for _ in 0..if a[1]=="sparkline" {n} else {0} {t.draw(|_|{}).unwrap();}
    let frame=t.draw(|f|match a[1].as_str(){
""" + "\n".join(arms) + """
        _=>panic!()
    }).unwrap();
    for c in &frame.buffer.content {
        println!("{}\\t{:?}\\t{:?}\\t{}\\t{:?}", c.symbol(),c.fg,c.bg,c.modifier.bits(),c.underline_color);
    }
}
""")
    subprocess.run(["cargo", "build", "--quiet"], cwd=work, check=True)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv)>1 else Path.home() / "ratatui")
