"""Compare complete cell buffers from the Rust and Blood examples."""
import argparse
import subprocess
from reference import EXAMPLES, ORACLE, ROOT

def frame(program, name, w, h, n, m):
    rows = subprocess.check_output([*program, name, *map(str,(w,h,n,m))],text=True).splitlines()
    assert len(rows)==w*h, (name,len(rows),w,h)
    return rows

def show(rows, w):
    for i in range(0,len(rows),w):
        print(''.join(cell.split('\t')[0] for cell in rows[i:i+w]).rstrip())

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('names',nargs='*')
    p.add_argument('--size',action='append')
    p.add_argument('--state',default='0,0')
    p.add_argument('--view',choices=['reference','blood'])
    p.add_argument('--bin',default=str(ROOT / 'batatui'))
    args=p.parse_args()
    passed=failed=0
    names = args.names or sorted(f.stem for f in EXAMPLES.glob("*.rs"))
    if not args.names and len(names) != 17:
        p.error("Expected 17 tagged widget examples. Run python3 tools/reference.py first.")
    for name in names:
        for size in args.size or ['40x12','80x24','121x39']:
            w,h=map(int,size.split('x'))
            n,m=map(int,args.state.split(','))
            if args.view!='blood':
                expected=frame([ORACLE], name,w,h,n,m)
                if args.view: show(expected,w)
            if args.view!='reference':
                actual=frame([args.bin,'--cells'],name,w,h,n,m)
                if args.view: show(actual,w)
            if args.view: continue
            bad=[i for i in range(w*h) if expected[i]!=actual[i]]
            if bad:
                failed+=1
                print(f'{name} {size} {n},{m}: {len(bad)} differing cells')
                for i in bad[:3]:
                    print(f'  {i%w},{i//w}: {expected[i]!r} != {actual[i]!r}')
            else:
                passed+=1
    if not args.view: print(f'{passed} matched, {failed} mismatched')
    raise SystemExit(bool(failed))
