#!/usr/bin/env python3
"""Build a membrane around every structure in a directory, and check each one.

A build that crashes is a build the user fixes. The one to be afraid of is a
build that finishes, writes a structure, and is wrong, because nothing
downstream will say so: GROMACS will minimize whatever it is given. So each
build here is held to three measurements, and each of them is something a
build can get wrong without failing.

  the closest pair of lipid heavy atoms   tiling brought two lipids together
                                          at a join
  the closest lipid atom to the protein   the carve missed a lipid inside the
                                          cutoff
  the atoms in the file against the       a column overflowed and atoms were
  number the build reported               lost

    python3 validation/fetch.py struct/
    python3 validation/build.py struct/ data/patches/pope_popg_3to1_180.pdb -o sweep

Each result is one of:

  ok       all three measurements are what they should be
  RESTING  the protein has no atoms between the phosphate planes, which is a
           peripheral or monotopic protein and a real thing to build
  GUARD    the build stopped on its own and said why
  SUSPECT  the build finished and one of the three is wrong
  CRASH    the build raised something else
  EMPTY    the file has no atoms once the dummy beads are stripped
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATCH_PAIR_SLACK = 0.03
CUTOFF_SLACK = 0.05


def footprint(path):
    """The wider of the two in-plane extents, and the number of atoms."""
    xs, ys, n = [], [], 0
    for line in open(path, errors="replace"):
        if line.startswith(("ATOM", "HETATM")) and line[17:20] != "DUM":
            xs.append(float(line[30:38]))
            ys.append(float(line[38:46]))
            n += 1
    return (max(max(xs) - min(xs), max(ys) - min(ys)), n) if n else (None, 0)


def strip_dummies(src, into):
    """Write the structure without the beads that mark the leaflet boundaries."""
    with open(src, errors="replace") as fh, open(into, "w") as out:
        for line in fh:
            if line.startswith(("ATOM", "HETATM")) and line[17:20] == "DUM":
                continue
            out.write(line)


def one(tag, src, patch, work, python, env, args):
    protein, system = work / f"{tag}_p.pdb", work / f"{tag}_s.gro"
    strip_dummies(src, protein)
    width, natoms = footprint(protein)
    if width is None:
        return (tag, "EMPTY", "no atoms once the dummy beads are stripped", 0, 0, 0, 0, 0.0)

    size = min(width + args.margin, args.max_size)
    start = time.time()
    done = subprocess.run(
        [python, "-m", "membranebuilder.cli", "build", str(patch), "--size", f"{size:.0f}",
         "--protein", str(protein), "--membrane-at", f"{args.membrane_at:g}",
         "-o", str(system)],
        capture_output=True, text=True, env=env)
    spent = time.time() - start

    if done.returncode != 0:
        said = [l for l in done.stderr.strip().splitlines() if l.strip()][-1]
        stopped_on_purpose = "--membrane-at" in said or "phosphate planes" in said
        return (tag, "GUARD" if stopped_on_purpose else "CRASH", said[:110], natoms, 0, 0, 0, spent)

    line = done.stdout.strip().splitlines()[0]

    def number(after):
        try:
            return float(line.split(after)[1].strip().split(" ")[0])
        except Exception:
            return float("nan")

    removed = number("lipids (")
    approach = number("closest lipid atom to the protein ")
    pair = number("closest pair of lipid heavy atoms ")
    written = int(open(system).readlines()[1])
    found = re.search(r"([0-9]+) atoms,", line)
    reported = int(found.group(1)) if found else -1
    resting = "no atoms between the phosphate planes" in done.stdout

    wrong = []
    if pair < args.patch_pair - PATCH_PAIR_SLACK:
        wrong.append(f"tiling made a {pair:.2f} A contact")
    if approach < args.cutoff - CUTOFF_SLACK:
        wrong.append(f"the carve left {approach:.2f} A")
    if written != reported:
        wrong.append(f"the file has {written} atoms, the report says {reported}")
    if resting:
        wrong.append("the protein does not cross the bilayer")

    if not wrong:
        kind = "ok"
    elif wrong == ["the protein does not cross the bilayer"]:
        kind = "RESTING"
    else:
        kind = "SUSPECT"
    return (tag, kind, "; ".join(wrong), natoms, removed, approach, pair, spent)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("structures", type=Path, help="directory of PDB files from fetch.py")
    ap.add_argument("patch", type=Path, help="the relaxed patch to tile")
    ap.add_argument("-o", "--out", type=Path, required=True, help="directory for the results")
    ap.add_argument("--names", type=Path, default=HERE / "opm_sample.tsv")
    ap.add_argument("--patch-pair", type=float, required=True,
                    help="the patch's own closest heavy-atom pair, which tiling must not beat")
    ap.add_argument("--cutoff", type=float, default=2.4, help="what the carve was told to clear")
    ap.add_argument("--margin", type=float, default=40.0, help="membrane wider than the protein by this")
    ap.add_argument("--max-size", type=float, default=420.0)
    ap.add_argument("--membrane-at", type=float, default=0.0,
                    help="the height in each file that belongs at the midplane; 0 for OPM")
    ap.add_argument("--python", default=sys.executable)
    args = ap.parse_args()

    names = {}
    if args.names.exists():
        names = dict(l.rstrip("\n").split("\t", 1) for l in open(args.names))

    args.out.mkdir(parents=True, exist_ok=True)
    env = {**os.environ}
    tags = sorted(p.stem for p in args.structures.glob("*.pdb"))
    rows = []
    for k, tag in enumerate(tags, 1):
        row = one(tag, args.structures / f"{tag}.pdb", args.patch, args.out, args.python, env, args)
        rows.append(row)
        for leftover in (args.out / f"{tag}_p.pdb", args.out / f"{tag}_s.gro"):
            if leftover.exists():
                leftover.unlink()
        print(f"{k:4d}/{len(tags)} {row[0]} {row[1]:8s} atoms {row[3]:7.0f} removed {row[4]:6.0f} "
              f"{row[5]:5.2f} {row[6]:5.2f} {row[7]:6.1f}s  {row[2][:70]}", flush=True)

    with open(args.out / "results.tsv", "w") as fh:
        for row in rows:
            fh.write("\t".join(str(v) for v in row) + "\t" + names.get(row[0], "") + "\n")
    for kind in ("CRASH", "SUSPECT", "GUARD", "EMPTY", "RESTING"):
        hits = [r for r in rows if r[1] == kind]
        print(f"\n==== {kind}: {len(hits)} ====")
        for r in hits:
            print(f"  {r[0]}  {r[2][:95]}   [{names.get(r[0], '')[:45]}]")
    print(f"\nclean: {sum(1 for r in rows if r[1] == 'ok')} of {len(rows)}")


if __name__ == "__main__":
    main()
