"""Run Ratatui's parameterized layout fixtures against the Blood implementation."""
from reference import WORK, ROOT
import re
import shutil
import subprocess

source = (WORK/'original/ratatui-core/src/layout/layout.rs').read_text()
cases = []
for group in source.split('#[rstest]')[1:]:
    fn = re.search(r'fn (\w+)\(',group)[1]
    for case in re.findall(r'^\s*#\[case(?:::\w+)?\((.*)\)\]',group,re.M):
        raw=case
        case = re.sub(r'\s+','',case).replace('u16::MAX','65535')
        cs = re.findall(r'(?:Fill|Min|Max|Length|Ratio|Percentage)\([0-9,]+\)',case)
        if not cs: continue
        flex = re.search('Flex::(\\w+)',case)
        spacing = re.search('Flex::\\w+,(-?\\d+)$',case)
        w = 50 if fn=='fixed_with_50_width' else 100
        gap = int(spacing[1]) if spacing else 0
        modes = [flex[1] if flex else 'Legacy']
        if fn=='table_length': w=int(case.split(',')[0]);gap=1;modes=['Start']
        kind = 'rects'
        if '"' in case:
            w=int(case.split(',')[1])
            expected = re.search('"([^"]*)"',raw)[1]
            kind='letters'
        elif fn=='length_is_higher_priority_in_flex':
            modes=['Start','End','Center','SpaceBetween','SpaceAround','SpaceEvenly']
            expected=case.split('vec![')[2].rstrip(']')
            kind='widths'
        elif '..' in case:
            pairs=[(int(a),int(b)-int(a)) for a,b in re.findall(r'(\d+)\.\.(\d+)',case)]
            expected=','.join(f'{a}:{b}' for a,b in pairs)
        else:
            if fn.startswith('split_with_spacers'): kind='gaps'
            pairs=re.findall(r'(?<!\w)\((\d+),(\d+)\)',case)
            assert pairs,case
            expected=','.join(f'{a}:{b}' for a,b in pairs)
        for mode in modes:
            cases.append((w,gap,mode,cs,kind,expected))

if len(cases) != 754:
    raise ValueError(f'Expected 754 layout cases from v0.30.2, extracted {len(cases)}')

work=WORK/'layout'
work.mkdir(exist_ok=True)
for path in ['layout.blood','core.blood','text.blood']:
    shutil.copy(ROOT / 'src' / path, work)
(work/'package.blood').write_text('Package { name: "batatui", entry: "batatui.main" }\n')
code=['''namespace batatui
priv fn run(w: u64, move cs: Vec<Constraint>, flex: Flex, spacing: i64, kind: str) -> str {
    let l = Layout { direction: .Horizontal, constraints: cs, flex, spacing }
    let (a,b) = l.split_with_spacers(rect(0,0,w,1))
    let pieces = if kind == "gaps" { move b } else { move a }
    let out = ""
    let screen = Buffer.new(rect(0,0,w,1))
    for i in 0..pieces.len() {
        let r = pieces[i]
        if kind == "letters" {
            let abc = "abcdefghijk"
            let _ = screen.write(r,repeat(abc[i..i+1].clone(),r.w),Style {})
        } else {
            if i > 0 { out.push(",") }
            if kind != "widths" { out.push("${r.x}:") }
            out.push("${r.w}")
        }
    }
    if kind == "letters" { for c in screen.cells { out.push(c.symbol) } }
    out
}
pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let out = ""
''']
for w,gap,mode,cs,kind,expected in cases:
    args=','.join('.'+v for v in cs)
    code.append(f'    out.push(run({w},[{args}],.{mode},{gap},"{kind}"))\n    out.push("\\n")\n')
code.append('    std.sys.Stdio.write_out(out)?\n}\n')
(work/'main.blood').write_text(''.join(code))
actual=subprocess.check_output(['blood','run'],cwd=work,text=True).splitlines()
assert len(actual)==len(cases),(len(actual),len(cases))
bad=0
for row,got in zip(cases,actual):
    if got!=row[-1]:
        print(*row,'got',got)
        bad+=1
print(f'{len(cases)-bad} matched, {bad} mismatched')
raise SystemExit(bool(bad))
