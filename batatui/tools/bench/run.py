"""Race two local consumers. Only the generated projects are compiled or edited."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from reference import CALLS, REV, ROOT, TAG, WORK

WIDGETS = ("block", "paragraph", "table", "chart", "canvas", "sparkline")
TRIMMED = "sparkline_trimmed"
SIZES = ((80, 24), (120, 40))


def examples(upstream):
    """Keep the original render functions, replacing only the interactive entry points."""
    modules, arms = [], []
    for case in (*WIDGETS, TRIMMED):
        name = "sparkline" if case == TRIMMED else case
        src = (upstream / "ratatui-widgets/examples" / f"{name}.rs").read_text()
        src = re.sub(r"^//!.*$|^use (?:color_eyre|crossterm|core::time).*?$", "", src, flags=re.M)
        src = re.sub(r"^fn main\(\).*?^}", "", src, flags=re.M | re.S)
        if case == TRIMMED:
            orig = ".repeat(area.width.into())"
            if src.count(orig) != 1:
                raise ValueError("Unexpected sparkline source")
            src = src.replace(orig, ".repeat(usize::from(area.width).div_ceil(10))")
        call = CALLS.get(name, "render(f)")
        modules.append(f"mod {case} {{\n{src}\npub fn draw(f:&mut ratatui::Frame,n:usize,m:usize){{{call};}}\n}}")
        arms.append(f'"{case}" => {case}::draw(f,i,i),')
    return "\n".join(modules) + """
pub fn draw(name:&str, f:&mut ratatui::Frame, i:usize) {
    match name {
""" + "\n".join(arms) + """
        _ => panic!("unknown example"),
    }
}
"""


def prepare(work, repo):
    git = ["git", "-C", repo]
    if subprocess.check_output(git + ["rev-parse", TAG + "^{}"], text=True).strip() != REV:
        raise ValueError(f"Expected {TAG} at {REV}")
    upstream = work / "upstream"
    with subprocess.Popen(git + ["archive", REV], stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
            archive.extractall(upstream, filter="data")
        if proc.wait():
            raise RuntimeError("git archive failed")
    rust = work / "rust"
    (rust / "src").mkdir(parents=True)
    shutil.copy(HERE / "Cargo.toml.in", rust / "Cargo.toml")
    shutil.copy(HERE / "Cargo.lock", rust)
    shutil.copy(HERE / "main.rs", rust / "src")
    (rust / "src/examples.rs").write_text(examples(upstream))
    blood = work / "blood"
    (blood / "app").mkdir(parents=True)
    (blood / "workspace.blood").write_text('Workspace { members: ["app","batatui"] }\n')
    (blood / "app/package.blood").write_text(
        'Package { name: "app", ffi: Ffi {}, entry: "app.main", '
        'deps: [Dep { name: "batatui", allow_ffi: true }] }\n'
    )
    shutil.copy(HERE / "main.blood", blood / "app")
    shutil.copytree(ROOT / "src", blood / "batatui/src")
    shutil.copy(ROOT / "package.blood", blood / "batatui")


def build(work, profile):
    rust = profile.startswith("rust")
    release = profile.endswith("release")
    cwd = work / ("rust" if rust else "blood")
    env = os.environ.copy()
    if rust:
        target = cwd / "target"
        env["CARGO_TARGET_DIR"] = str(target)
        if profile == "rust-dev-debug0":
            env["CARGO_PROFILE_DEV_DEBUG"] = "0"
        cmd = ["cargo", "build", "--locked", "--offline", "--quiet"]
        if release:
            cmd.append("--release")
        if profile == "rust-dev-headless":
            cmd.append("--no-default-features")
        binary = target / ("release" if release else "debug") / "bench-ui"
        source = cwd / "src/main.rs"
    else:
        if profile.startswith("blood-isolated-"):
            cache = work / "fresh-cache"
            if cache.exists():
                shutil.rmtree(cache)
            env["XDG_CACHE_HOME"] = str(cache / "home/.cache")
            env["HOME"] = str(cache / "home")
            (cache / "home").mkdir(parents=True)
            env["BLOOD_CACHE_DIR"] = str(cache / "home/.cache/blood")
        target = cwd / ".blood"
        cmd = ["blood", "build", "app.main", "--release" if release else "--dev", "-o", "bench"]
        binary = cwd / "bench"
        source = cwd / "app/main.blood"
    if target.exists():
        shutil.rmtree(target)
    binary.unlink(missing_ok=True)
    original = (HERE / source.name).read_text()
    source.write_text(original)

    def timed():
        start = time.perf_counter_ns()
        subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=subprocess.DEVNULL)
        return (time.perf_counter_ns() - start) / 1e9

    def verify(expected):
        rows = subprocess.check_output([binary, "label", "7", "1", "1", "0", "check"])
        if b"".join(row.split(b"\t")[0] for row in rows.splitlines()) != expected:
            raise ValueError(f"{profile} produced the wrong label")

    sample = {"clean": timed()}
    verify(b"Frame A")
    if profile.startswith("blood-isolated-") and not list((cache / "home/.cache/blood/objs").glob("*.o")):
        raise RuntimeError("Could not isolate the Blood object cache")
    sample["noop"] = timed()
    source.write_text(original.replace("Frame A", "Frame B"))
    sample["edit"] = timed()
    verify(b"Frame B")
    if release:
        # Keep a copy with the original label for the paired render trials.
        source.write_text(original)
        timed()
        verify(b"Frame A")
        shutil.copy(binary, work / profile)
    return sample


def builds(work, rounds):
    profiles = ["rust-dev", "blood-dev", "rust-dev-debug0", "blood-release", "rust-release"]
    samples = {profile: [] for profile in profiles}
    for i in range(rounds):
        for profile in profiles:
            sample = build(work, profile)
            print(i + 1, profile, sample, flush=True)
            samples[profile].append(sample)
        profiles = profiles[2:] + profiles[:2]
    return samples


def isolated_builds(work, rounds):
    samples = {"blood-isolated-dev": [], "blood-isolated-release": []}
    for i in range(rounds):
        for profile in samples:
            sample = build(work, profile)
            print(i + 1, profile, sample, flush=True)
            samples[profile].append(sample)
    return samples


def headless(work, rounds):
    rust = work / "rust"
    # Keep the optional defaults in the dependency graph so one lockfile covers both runs.
    manifest = rust / "Cargo.toml"
    manifest.write_text(manifest.read_text().replace(
        'path = "../upstream/ratatui"',
        'path = "../upstream/ratatui", default-features = false, '
        'features = ["std", "layout-cache", "underline-color"]'
    ) + '\n[features]\ndefault = ["ratatui/default"]\n')
    results = []
    for i in range(rounds):
        sample = build(work, "rust-dev-headless")
        print(i + 1, "rust-dev-headless", sample, flush=True)
        results.append(sample)
    for name in WIDGETS:
        args = [name, "80", "24", "2", "0", "check"]
        if (subprocess.check_output([rust / "target/debug/bench-ui", *args]) !=
                subprocess.check_output([work / "rust-release", *args])):
            raise ValueError(f"{name} differs in headless mode")
    return results


def render(work, trials, frames, warmup):
    rows = []
    for w, h in SIZES:
        for name in ("blank", "label", *WIDGETS):
            variants = {"rust": name, "blood": name}
            if name == "sparkline":
                variants["trimmed"] = TRIMMED

            def run(variant, check):
                binary = work / ("blood-release" if variant == "blood" else "rust-release")
                args = (variants[variant], w, h, frames, warmup, "check" if check else "time")
                return subprocess.check_output([binary, *map(str, args)])

            # Validate the full sequence separately so the timed loops do no I/O.
            reference = run("rust", True)
            if reference.count(b"\n") != w * h * (frames + warmup):
                raise ValueError(f"{name} returned a partial frame")
            for variant in list(variants)[1:]:
                if run(variant, True) != reference:
                    raise ValueError(f"{name} {w}x{h} differs in {variant}")
            last = b"\n".join(reference.rsplit(b"\n", w * h + 1)[-w * h - 1:])
            ns = {variant: [] for variant in variants}
            order = list(variants)
            for _ in range(trials):
                for variant in order:
                    elapsed, output = run(variant, False).split(b"\n", 1)
                    if output != last or int(elapsed) <= 0:
                        raise ValueError(f"{name} invalid timed run in {variant}")
                    ns[variant].append(int(elapsed))
                order = order[1:] + order[:1]
            rows.append(dict(width=w, height=h, case=name, elapsed_ns=ns,
                             sequence_sha256=hashlib.sha256(reference).hexdigest()))
            print(w, h, name, {k: round(statistics.median(v) / frames / 1000, 2)
                               for k, v in ns.items()}, flush=True)
    return rows


def version(*args):
    return subprocess.check_output(args, text=True, cwd=ROOT).strip()


def combine(rows, repeat):
    for first, second in zip(rows, repeat, strict=True):
        if first["sequence_sha256"] != second["sequence_sha256"]:
            raise ValueError(f"Different frames in second pass for {first['case']}")
        for variant, values in first["elapsed_ns"].items():
            values.extend(second["elapsed_ns"][variant])


def measure(work, samples, quick, cpu):
    trials, frames, warmup = (1, 10, 2) if quick else (12, 300, 20)
    affinity = os.sched_getaffinity(0)
    os.sched_setaffinity(0, {cpu})
    try:
        rows = render(work, trials, frames, warmup)
        if not quick:
            combine(rows, render(work, trials, frames, warmup))
    finally:
        os.sched_setaffinity(0, affinity)
    model = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                 if line.startswith("model name"))
    return {
        "date": time.strftime("%Y-%m-%d"),
        "system": f"{platform.system()} {platform.release()} {platform.machine()}",
        "cpu": model, "build_cpus": sorted(affinity), "render_cpu": cpu,
        "blood": version("blood", "--version"), "rustc": version("rustc", "-V"),
        "cargo": version("cargo", "-V"), "ratatui": REV,
        "batatui_src_tree": version("git", "rev-parse", "HEAD:src"),
        "build_seconds": samples, "warmup_frames": warmup, "timed_frames": frames,
        "render": rows, "trials_per_pass": trials,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "ratatui")
    parser.add_argument("--cpu", type=int, default=min(os.sched_getaffinity(0)))
    parser.add_argument("--quick", action="store_true", help="smoke test only")
    parser.add_argument("--output", type=Path, default=WORK / "bench-results.json")
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK, prefix="race-") as directory:
        work = Path(directory)
        prepare(work, args.repo)
        # Dependency downloads never enter build timings.
        host = re.search(r"^host: (.*)$", version("rustc", "-vV"), re.M).group(1)
        subprocess.run(["cargo", "fetch", "--locked", "--target", host], cwd=work / "rust", check=True)
        rounds = 1 if args.quick else 5
        samples = builds(work, rounds)
        samples.update(isolated_builds(work, rounds))
        samples["rust-dev-headless"] = headless(work, rounds)
        results = measure(work, samples, args.quick, args.cpu)
        args.output.write_text(json.dumps(results, indent=2) + "\n")
        print(args.output)


if __name__ == "__main__":
    main()
