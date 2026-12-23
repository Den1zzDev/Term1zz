#!/bin/sh
# Build the public API from a package outside this source tree.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cd "$d"
mkdir app
mkdir rat
cp "$root/package.blood" rat/
cp -R "$root/src" rat/
echo 'Workspace { members: ["app","rat"] }' > workspace.blood
echo 'Package { name: "app", entry: "app.main", deps: [Dep { name: "batatui", allow_ffi: true }] }' > app/package.blood
cat > app/main.blood <<'BLOOD'
namespace app
pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let area = batatui.rect(0,0,15,3)
    let f = batatui.Terminal {}.frame(area)
    let w = batatui.Bordered { block: batatui.Block { title: "Test" }, content: "Hello" }
    f.render_widget(w,area)
    std.sys.Stdio.write_out(f.buffer.plain())?
}
BLOOD
blood run app.main > actual
cat > expected <<'FRAME'
┌Test─────────┐
│Hello        │
└─────────────┘
FRAME
diff -u expected actual
echo 'External Blood package passed'
