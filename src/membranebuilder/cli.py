"""Command line: patch, relax, build, report."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from . import analyze, assemble, patch as patch_module, relax, structure as structure_module
from .lipid import load_lipid


def _templates(paths: list[str], ratios: list[float]):
    if len(paths) != len(ratios):
        raise SystemExit("give one --ratio for each --lipid")
    return [load_lipid(p) for p in paths]


def cmd_patch(args) -> int:
    templates = _templates(args.lipid, args.ratio)
    built, report = patch_module.build_patch(
        templates,
        args.ratio,
        box_x=args.box,
        box_y=args.box,
        area_per_lipid=args.area,
        lower_ratios=args.lower_ratio,
        midplane_gap=args.midplane_gap,
        water_thickness=args.water,
        clash=args.clash,
        seed=args.seed,
    )
    structure_module.write(args.output, built, remark="bilayer patch, before relaxation")
    print(report)
    if args.prepare_relaxation:
        directory = relax.prepare_relaxation(
            args.prepare_relaxation, built, report.counts, temperature=args.temperature
        )
        print(f"GROMACS inputs written to {directory}; run run.sh there")
    return 0


def cmd_build(args) -> int:
    relaxed = structure_module.read_pdb(args.patch) if args.patch.endswith(".pdb") else None
    if relaxed is None:
        raise SystemExit("the patch must be a .pdb file with a CRYST1 box")
    if relaxed.box is None:
        raise SystemExit(f"{args.patch} has no CRYST1 line, so its periodic box is unknown")

    system, report = assemble.build_system(
        relaxed,
        size_x=args.size,
        size_y=args.size,
        protein_path=args.protein,
        protein_z_shift=args.protein_z,
        protein_cutoff=args.protein_cutoff,
        water_thickness=args.water,
    )
    structure_module.write(args.output, system, remark="membrane built by membranebuilder")
    print(report)
    return 0


def cmd_shrink(args) -> int:
    from . import compress

    built = structure_module.read(args.structure)
    before = float(built.box[0] * built.box[1])
    out = compress.shrink(built, args.factor)
    after = float(out.box[0] * out.box[1])
    structure_module.write(args.output, out)
    n = out.n_residues
    print(
        f"{n} molecules moved closer: box area {before:.0f} -> {after:.0f} A^2, "
        f"{before / n * 2:.1f} -> {after / n * 2:.1f} A^2 per lipid"
    )
    return 0


def cmd_stages(args) -> int:
    from . import compress

    for factor in compress.stages(args.frm, args.to, step=args.step):
        print(f"{factor:.6f}")
    return 0


def cmd_strip_core_water(args) -> int:
    from . import compress

    built = structure_module.read(args.structure)
    out, removed = compress.strip_core_water(built, args.lipids, margin=args.margin)
    structure_module.write(args.output, out)
    print(f"removed {removed} water molecules from the hydrophobic core")

    if args.topology:
        _rewrite_water_count(args.topology, out, args.lipids)
    return 0


def _rewrite_water_count(path, structure, lipid_resnames) -> None:
    """Put the surviving water count back into topol.top.

    The topology has to agree with the structure atom for atom or grompp stops,
    and `gmx solvate` wrote the count before any water was removed.
    """
    water = {"SOL", "HOH", "TIP3", "WAT"}
    residue = structure.residue_index
    is_water = np.isin(structure.resname, list(water))
    count = len(np.unique(residue[is_water]))

    lines = Path(path).read_text().splitlines()
    for i, line in enumerate(lines):
        parts = line.split()
        if len(parts) == 2 and parts[0] in water and parts[1].isdigit():
            lines[i] = f"{parts[0]:<10s} {count:d}"
            break
    else:
        lines.append(f"SOL        {count:d}")
    Path(path).write_text("\n".join(lines) + "\n")
    print(f"topology updated: {count} water molecules")


def cmd_report(args) -> int:
    built = structure_module.read(args.structure)
    print(analyze.describe(built, args.lipids))
    if args.chiral_center:
        resname, center, *substituents = args.chiral_center
        if len(substituents) != 3:
            raise SystemExit("--chiral-center takes a residue name, the center and three neighbors")
        signs = analyze.handedness(built, resname, center, tuple(substituents))
        positive = int((signs > 0).sum())
        negative = int((signs < 0).sum())
        verdict = "one handedness throughout" if min(positive, negative) == 0 else "TWO HANDEDNESSES: one leaflet is mirrored"
        print(f"{resname} {center}: {positive} positive, {negative} negative -> {verdict}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="membranebuilder", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("patch", help="build a small bilayer patch to be equilibrated")
    p.add_argument("--lipid", action="append", required=True, help="a lipid PDB file; repeat for a mixture")
    p.add_argument("--ratio", action="append", type=float, required=True, help="the proportion of the lipid before it")
    p.add_argument("--lower-ratio", action="append", type=float,
                   help="the proportion of each lipid in the lower leaflet, for an asymmetric membrane")
    p.add_argument("--box", type=float, default=70.0, help="patch size in x and y, angstroms")
    p.add_argument("--area", type=float, default=80.0, help="area per lipid to start from, square angstroms")
    p.add_argument("--midplane-gap", type=float, default=2.0, help="gap between the tail tips of the leaflets")
    p.add_argument("--water", type=float, default=20.0, help="empty z left for water on each side")
    p.add_argument("--clash", type=float, default=patch_module.DEFAULT_CLASH, help="heavy-atom overlap distance")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--temperature", type=float, default=303.15)
    p.add_argument("--prepare-relaxation", metavar="DIR", help="also write GROMACS inputs here")
    p.add_argument("-o", "--output", default="patch.pdb")
    p.set_defaults(func=cmd_patch)

    b = sub.add_parser("build", help="tile a relaxed patch into a full system")
    b.add_argument("patch", help="the equilibrated patch, a PDB file with a CRYST1 box")
    b.add_argument("--size", type=float, required=True, help="requested size in x and y, angstroms")
    b.add_argument("--protein", help="a protein PDB file to put in the membrane")
    b.add_argument("--protein-z", type=float, default=0.0, help="move the protein along z, angstroms")
    b.add_argument("--protein-cutoff", type=float, default=2.4, help="remove lipids closer than this to the protein")
    b.add_argument("--water", type=float, default=20.0, help="water left above and below the protein")
    b.add_argument("-o", "--output", default="system.pdb")
    b.set_defaults(func=cmd_build)

    sh = sub.add_parser("shrink", help="move whole molecules closer in the plane")
    sh.add_argument("structure")
    sh.add_argument("--factor", type=float, required=True, help="length scale factor, below 1")
    sh.add_argument("-o", "--output", required=True)
    sh.set_defaults(func=cmd_shrink)

    st = sub.add_parser("stages", help="print the shrink factors from one area per lipid to another")
    st.add_argument("--from", dest="frm", type=float, required=True)
    st.add_argument("--to", type=float, required=True)
    st.add_argument("--step", type=float, default=0.05, help="most of the area taken off per stage")
    st.set_defaults(func=cmd_stages)

    sw = sub.add_parser("strip-core-water", help="remove water that solvate put inside the bilayer")
    sw.add_argument("structure")
    sw.add_argument("--lipids", nargs="+", required=True)
    sw.add_argument("--margin", type=float, default=4.0,
                    help="how far inside the phosphate planes the core starts, angstroms")
    sw.add_argument("--topology", help="topol.top to correct the water count in")
    sw.add_argument("-o", "--output", required=True)
    sw.set_defaults(func=cmd_strip_core_water)

    r = sub.add_parser("report", help="measure a membrane")
    r.add_argument("structure")
    r.add_argument("--lipids", nargs="+", required=True, help="residue names of the lipids")
    r.add_argument("--chiral-center", nargs="+", metavar="ARG",
                   help="residue name, the chiral atom and its three neighbors, e.g. POPC C2 O21 C1 C3")
    r.set_defaults(func=cmd_report)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
