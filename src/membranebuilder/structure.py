"""Atoms, residues and fixed-column PDB/GRO files.

Everything in this package passes atoms around as one `Structure`: parallel
numpy arrays plus an (N, 3) array of coordinates in angstroms.  The arrays are
kept rather than a per-atom object because a tiled membrane holds millions of
atoms.

The PDB format gives the atom serial five columns and the residue number four.
Writing a number that does not fit pushes every later field one column to the
right, and a reader that goes by columns then returns wrong coordinates.  The
writer here wraps both numbers, as GROMACS does, so the columns always hold.
Wrapping is safe because a reader finds residue boundaries from a change in the
number, not from its value, and consecutive residues never collide.
"""

from __future__ import annotations

import gzip
from dataclasses import dataclass, replace

import numpy as np

# Fixed columns of an ATOM/HETATM record, zero-based half-open slices.
_COL = {
    "record": (0, 6),
    "serial": (6, 11),
    "name": (12, 16),
    "altloc": (16, 17),
    # The standard puts the residue name in 18-20 and leaves column 21 blank.
    # Lipid force fields routinely use four-letter names (POPC, CHL1) and run
    # them into column 21, so the name is read from all four columns and
    # stripped; a three-letter name is unaffected.
    "resname": (17, 21),
    "chain": (21, 22),
    "resseq": (22, 26),
    "icode": (26, 27),
    "x": (30, 38),
    "y": (38, 46),
    "z": (46, 54),
    "occupancy": (54, 60),
    "bfactor": (60, 66),
    "element": (76, 78),
}

# Elements whose atoms are not counted as heavy atoms.
_LIGHT = {"H", "D"}


@dataclass
class Structure:
    """A set of atoms.

    Attributes
    ----------
    coord : (N, 3) float array, angstroms.
    name, resname, chain, icode, element : (N,) str arrays.
    resid : (N,) int array, the residue number as it was read.  It is used only
        to find residue boundaries; the writer assigns its own numbers.
    record : (N,) str array, "ATOM" or "HETATM".
    box : (3,) float array or None, the periodic box in angstroms.  Only
        orthorhombic boxes are supported, which is what a membrane patch needs.
    """

    coord: np.ndarray
    name: np.ndarray
    resname: np.ndarray
    chain: np.ndarray
    resid: np.ndarray
    icode: np.ndarray
    element: np.ndarray
    record: np.ndarray
    box: np.ndarray | None = None

    def __post_init__(self) -> None:
        n = len(self.coord)
        for field in ("name", "resname", "chain", "resid", "icode", "element", "record"):
            if len(getattr(self, field)) != n:
                raise ValueError(f"{field} has {len(getattr(self, field))} entries, coord has {n}")
        if self.box is not None:
            self.box = np.asarray(self.box, dtype=float)

    def __len__(self) -> int:
        return len(self.coord)

    # -- selection and combination -------------------------------------------------

    def __getitem__(self, sel) -> "Structure":
        sel = np.asarray(sel)
        return Structure(
            coord=self.coord[sel],
            name=self.name[sel],
            resname=self.resname[sel],
            chain=self.chain[sel],
            resid=self.resid[sel],
            icode=self.icode[sel],
            element=self.element[sel],
            record=self.record[sel],
            box=None if self.box is None else self.box.copy(),
        )

    def translated(self, shift) -> "Structure":
        return replace(self, coord=self.coord + np.asarray(shift, dtype=float))

    def with_box(self, box) -> "Structure":
        return replace(self, box=np.asarray(box, dtype=float))

    @property
    def heavy(self) -> np.ndarray:
        """Boolean mask of the atoms that are not hydrogen."""
        return ~np.isin(self.element, list(_LIGHT))

    @property
    def residue_start(self) -> np.ndarray:
        """Index of the first atom of each residue, in file order.

        A residue ends where the chain, residue number, insertion code or
        residue name changes.  This is how a PDB reader finds residues, and it
        is why wrapped residue numbers are safe.
        """
        if len(self) == 0:
            return np.zeros(0, dtype=int)
        changed = (
            (self.chain[1:] != self.chain[:-1])
            | (self.resid[1:] != self.resid[:-1])
            | (self.icode[1:] != self.icode[:-1])
            | (self.resname[1:] != self.resname[:-1])
        )
        return np.concatenate(([0], np.flatnonzero(changed) + 1))

    @property
    def residue_index(self) -> np.ndarray:
        """Per-atom index of the residue the atom belongs to, counting from 0."""
        starts = self.residue_start
        idx = np.zeros(len(self), dtype=np.int64)
        idx[starts[1:]] = 1
        return np.cumsum(idx)

    @property
    def n_residues(self) -> int:
        return len(self.residue_start)


def concatenate(parts: list[Structure], box=None) -> Structure:
    """Join structures end to end, keeping the order given."""
    parts = [p for p in parts if len(p) > 0]
    if not parts:
        raise ValueError("nothing to concatenate")
    return Structure(
        coord=np.concatenate([p.coord for p in parts]),
        name=np.concatenate([p.name for p in parts]),
        resname=np.concatenate([p.resname for p in parts]),
        chain=np.concatenate([p.chain for p in parts]),
        resid=np.concatenate([p.resid for p in parts]),
        icode=np.concatenate([p.icode for p in parts]),
        element=np.concatenate([p.element for p in parts]),
        record=np.concatenate([p.record for p in parts]),
        box=None if box is None else np.asarray(box, dtype=float),
    )


# -- reading ---------------------------------------------------------------------


def _open_text(path):
    """Open a text file, decompressing it when the name says it is gzipped.

    Structures come from the PDB and from the OPM database compressed as often
    as not, and decompressing one before reading it is a step with nothing in
    it.
    """
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path, "r")


def _guess_element(name: str, resname: str) -> str:
    """Work out the element when columns 77-78 are blank.

    The atom name is read the way the PDB format writes it: the element is
    right-justified in the first two columns, so a name that starts in column 13
    (a leading non-space) is a two-letter element unless it is a hydrogen with a
    numeric prefix.
    """
    raw = name
    stripped = raw.strip()
    if not stripped:
        return ""
    if stripped[0].isdigit():
        stripped = stripped.lstrip("0123456789")
        if not stripped:
            return ""
    if raw[0] != " " and len(stripped) >= 2 and stripped[:2].isalpha():
        two = stripped[:2].capitalize()
        # Lipid and protein names are almost all C, N, O, P, S, H; a two-letter
        # read is right only for the few metals and halogens that occur.
        if two in {"Cl", "Na", "Mg", "Zn", "Fe", "Ca", "Mn", "Cu", "Br", "Se", "Li", "Cs", "Rb"}:
            return two.upper()
    return stripped[0].upper()


def read_pdb(path) -> Structure:
    """Read ATOM and HETATM records by fixed columns.

    TER, CONECT and every other record is dropped: this package writes its own.
    A CRYST1 line sets the box, unless its cell angles are not all right
    angles.  Only orthorhombic boxes are supported, so a triclinic or
    hexagonal cell leaves the box unset rather than being rounded to its
    diagonal, and a build that needs the box then stops instead of tiling the
    wrong shape.

    Two dialects of the format would otherwise be read as extra atoms.  Where
    a residue was modeled in more than one position the file carries both,
    distinguished by the alternate-location letter in column 17, and taking
    them all gives two copies of part of the protein about a bond length
    apart.  163 of the 1,000 structures in the sweep do this.  An NMR or
    cryo-EM ensemble carries every model in one file between MODEL and ENDMDL
    records, and taking them all gives up to 32 superimposed copies of the
    whole thing.  Here the first alternate location of each atom and the first
    model are kept, which is what every other reader does.

    A file whose name ends in .gz is decompressed as it is read.
    """
    coord, name, resname, chain, resid, icode, element, record = ([] for _ in range(8))
    box = None
    # Atoms already taken at an alternate location, keyed by the residue and
    # atom name, so that only the first letter of a set is kept.
    taken: set = set()
    past_first_model = False
    # The residue column holds four digits, so a structure with more than 9,999
    # residues in a chain overflows it and the depositor writes **** instead.
    # Both of the large assemblies we tried from the OPM database do this.  The
    # number is gone, so these rebuild it.
    counted = 0
    names_here = None
    previous = (None, None)
    with _open_text(path) as handle:
        for line in handle:
            if line.startswith("CRYST1"):
                try:
                    cell = [float(line[6:15]), float(line[15:24]), float(line[24:33])]
                    angles = [float(line[33:40]), float(line[40:47]), float(line[47:54])]
                except ValueError:
                    box = None
                    continue
                box = cell if all(abs(a - 90.0) < 0.5 for a in angles) else None
                continue
            if line.startswith("ENDMDL"):
                past_first_model = True
                continue
            if past_first_model:
                continue
            if not (line.startswith("ATOM") or line.startswith("HETATM")):
                continue
            if len(line) < 54:
                raise ValueError(f"short ATOM record in {path}: {line!r}")
            if line[16] != " ":
                key = (line[12:16], line[17:27])
                if key in taken:
                    continue
                taken.add(key)

            def field(key: str) -> str:
                a, b = _COL[key]
                return line[a:b]

            coord.append((float(field("x")), float(field("y")), float(field("z"))))
            raw_name = field("name")
            name.append(raw_name.strip())
            resname.append(field("resname").strip())
            ch = field("chain").strip()
            chain.append(ch if ch else "A")
            try:
                number = int(field("resseq"))
                counted, names_here = number, None
            except ValueError:
                # Atom names are unique within a residue, so a name that has
                # already appeared means the next residue has started.
                here = raw_name.strip()
                if (names_here is None or here in names_here
                        or (resname[-1], ch) != previous):
                    counted += 1
                    names_here = set()
                names_here.add(here)
                number = counted
            previous = (resname[-1], ch)
            resid.append(number)
            icode.append(field("icode").strip())
            el = line[76:78].strip() if len(line) >= 78 else ""
            element.append(el.upper() if el else _guess_element(raw_name, field("resname")))
            record.append(line[:6].strip())

    if not coord:
        raise ValueError(f"no ATOM or HETATM records in {path}")
    return Structure(
        coord=np.asarray(coord, dtype=float),
        name=np.asarray(name, dtype=object),
        resname=np.asarray(resname, dtype=object),
        chain=np.asarray(chain, dtype=object),
        resid=np.asarray(resid, dtype=np.int64),
        icode=np.asarray(icode, dtype=object),
        element=np.asarray(element, dtype=object),
        record=np.asarray(record, dtype=object),
        box=None if box is None else np.asarray(box, dtype=float),
    )


# -- writing ---------------------------------------------------------------------


def _pdb_atom_name(name: str, element: str) -> str:
    """Put an atom name in its four columns the way the format asks.

    A one-letter element is indented by one column so that the element letter
    sits in column 14.  Readers that guess the element from the name rely on it.
    """
    name = name.strip()
    if len(name) >= 4:
        return name[:4]
    if len(element) == 1 and not name[:1].isdigit():
        return f" {name:<3}"
    return f"{name:<4}"


def _pdb_resname(resname: str) -> str:
    """Four columns for the residue name, 18 to 21.

    A three-letter name is right-justified in 18-20 with column 21 blank, as
    the standard asks.  A four-letter lipid name fills all four, which is what
    every lipid force field writes and reads.
    """
    resname = resname.strip()[:4]
    if len(resname) <= 3:
        return f"{resname:>3s} "
    return resname


def write_pdb(path, structure: Structure, *, remark: str | None = None) -> None:
    """Write a PDB file whose columns hold for any number of atoms.

    The atom serial is written modulo 100000 and the residue number modulo
    10000, so neither can push the coordinates out of their columns.  Residue
    numbers are assigned from the residue boundaries of the structure, not
    copied, so a tiled membrane gets a new number for every copy.
    """
    res_index = structure.residue_index
    n = len(structure)
    coord = structure.coord
    if not np.all(np.isfinite(coord)):
        raise ValueError("coordinates contain NaN or infinity")
    if np.any(np.abs(coord) >= 10000.0):
        raise ValueError(
            "a coordinate is at least 10000 A and will not fit the PDB format; write GRO instead"
        )

    lines = []
    if remark is not None:
        for piece in remark.splitlines():
            lines.append(f"REMARK    {piece}\n")
    if structure.box is not None:
        bx, by, bz = structure.box
        lines.append(f"CRYST1{bx:9.3f}{by:9.3f}{bz:9.3f}  90.00  90.00  90.00 P 1           1\n")

    # The per-atom text is built with numpy rather than a loop over atoms.  A
    # membrane of fourteen million atoms is the case this package is for, and
    # formatting one line at a time in Python is then the slowest step of the
    # whole build.
    serial = np.char.mod("%5d", (np.arange(1, n + 1) % 100000))
    resseq = np.char.mod("%4d", ((res_index + 1) % 10000))

    # The parts that do not change with position are the same for every copy of
    # a lipid, so they are formatted once per distinct value and then indexed.
    head = _per_atom_prefix(structure)
    x = np.char.mod("%8.3f", coord[:, 0])
    y = np.char.mod("%8.3f", coord[:, 1])
    z = np.char.mod("%8.3f", coord[:, 2])
    tail = _per_atom_suffix(structure)

    body = head[0]
    body = np.char.add(body, serial)
    body = np.char.add(body, head[1])
    body = np.char.add(body, resseq)
    body = np.char.add(body, head[2])
    body = np.char.add(body, x)
    body = np.char.add(body, y)
    body = np.char.add(body, z)
    body = np.char.add(body, tail)

    breaks = _chain_breaks(structure)
    with open(path, "w") as handle:
        handle.writelines(lines)
        start = 0
        for stop in list(breaks) + [n]:
            handle.write("\n".join(body[start:stop].tolist()))
            handle.write("\n")
            if stop < n:
                last = stop - 1
                handle.write(
                    "TER   {serial:5d}      {resname:4s}{chain:1s}{resseq:4d}\n".format(
                        serial=(stop + 1) % 100000,
                        resname=_pdb_resname(structure.resname[last]),
                        chain=(structure.chain[last] or "A")[:1],
                        resseq=(res_index[last] + 1) % 10000,
                    )
                )
            start = stop
        handle.write("END\n")


def _per_atom_prefix(structure: Structure):
    """The three constant pieces of an ATOM line, around the two numbers.

    Returned as (before the serial, between the serial and the residue number,
    after the residue number).  Each is built by formatting the distinct
    (name, resname, chain, icode, record, element) combinations once: a
    membrane has a handful of them and millions of atoms.
    """
    keys = np.array(
        [
            f"{r}\x00{nm}\x00{rn}\x00{ch}\x00{ic}\x00{el}"
            for r, nm, rn, ch, ic, el in zip(
                structure.record,
                structure.name,
                structure.resname,
                structure.chain,
                structure.icode,
                structure.element,
            )
        ],
        dtype=object,
    )
    unique, inverse = np.unique(keys, return_inverse=True)

    before, middle, after = [], [], []
    for key in unique:
        record, name, resname, chain, icode, element = key.split("\x00")
        before.append(f"{record:<6s}")
        middle.append(f" {_pdb_atom_name(name, element):4s} {_pdb_resname(resname)}{(chain or 'A')[:1]:1s}")
        after.append(f"{(icode or ' ')[:1]:1s}   ")
    return (
        np.asarray(before, dtype="U6")[inverse],
        np.asarray(middle, dtype="U11")[inverse],
        np.asarray(after, dtype="U4")[inverse],
    )


def _per_atom_suffix(structure: Structure) -> np.ndarray:
    """Occupancy, B factor and the element, which end the line."""
    elements = np.asarray([f"  1.00  0.00          {e[:2]:>2s}" for e in structure.element], dtype=object)
    unique, inverse = np.unique(elements, return_inverse=True)
    return np.asarray(list(unique), dtype="U32")[inverse]


def _chain_breaks(structure: Structure) -> np.ndarray:
    """Where one chain ends and the next begins."""
    if len(structure) == 0:
        return np.zeros(0, dtype=int)
    return np.flatnonzero(structure.chain[1:] != structure.chain[:-1]) + 1


def write_gro(path, structure: Structure, *, title: str = "built by membranebuilder") -> None:
    """Write a GROMACS .gro file, in nanometers.

    A .gro file is the better choice for a membrane of millions of atoms: it is
    smaller than a PDB and GROMACS reads it without a topology.  Its own number
    fields are five columns wide, so they are wrapped in the same way.
    """
    res_index = structure.residue_index
    n = len(structure)
    nm = structure.coord / 10.0
    labels = np.asarray(
        [f"{r[:5]:<5s}{a[:5]:>5s}" for r, a in zip(structure.resname, structure.name)],
        dtype=object,
    )
    unique, inverse = np.unique(labels, return_inverse=True)
    label = np.asarray(list(unique), dtype="U10")[inverse]

    body = np.char.mod("%5d", ((res_index + 1) % 100000))
    body = np.char.add(body, label)
    body = np.char.add(body, np.char.mod("%5d", (np.arange(1, n + 1) % 100000)))
    body = np.char.add(body, np.char.mod("%8.3f", nm[:, 0]))
    body = np.char.add(body, np.char.mod("%8.3f", nm[:, 1]))
    body = np.char.add(body, np.char.mod("%8.3f", nm[:, 2]))

    lines = [f"{title}\n", f"{n:d}\n", "\n".join(body.tolist()), "\n"]
    if structure.box is None:
        extent = structure.coord.max(axis=0) - structure.coord.min(axis=0)
        box = extent / 10.0
    else:
        box = structure.box / 10.0
    lines.append(f"{box[0]:10.5f}{box[1]:10.5f}{box[2]:10.5f}\n")
    with open(path, "w") as handle:
        handle.writelines(lines)


def write(path, structure: Structure, **kwargs) -> None:
    """Write by the file's extension."""
    path = str(path)
    if path.endswith(".gro"):
        write_gro(path, structure, **{k: v for k, v in kwargs.items() if k == "title"})
    elif path.endswith(".pdb"):
        write_pdb(path, structure, **{k: v for k, v in kwargs.items() if k == "remark"})
    else:
        raise ValueError(f"unknown output format: {path}")


def read_gro(path) -> Structure:
    """Read a GROMACS .gro file, converting nanometers to angstroms.

    The format is fixed-width after the first two lines: five columns for the
    residue number, five for the residue name, five for the atom name, five for
    the serial, then three coordinates of eight columns each.
    """
    with _open_text(path) as handle:
        lines = handle.read().splitlines()
    n = int(lines[1])
    body = lines[2 : 2 + n]
    coord = np.empty((n, 3), dtype=float)
    name = np.empty(n, dtype=object)
    resname = np.empty(n, dtype=object)
    resid = np.empty(n, dtype=np.int64)
    for i, line in enumerate(body):
        resid[i] = int(line[0:5])
        resname[i] = line[5:10].strip()
        name[i] = line[10:15].strip()
        coord[i] = (float(line[20:28]), float(line[28:36]), float(line[36:44]))
    coord *= 10.0
    cell = [float(v) for v in lines[2 + n].split()]
    if len(cell) > 3 and any(abs(v) > 1e-6 for v in cell[3:]):
        raise ValueError(
            f"{path} has a triclinic box and only orthorhombic boxes are supported. "
            "Relax the patch in a rectangular box, or convert it with "
            "gmx trjconv -ur rect."
        )
    box = np.asarray(cell[:3], dtype=float) * 10.0
    element = np.asarray([_guess_element(f" {a:<3s}"[:4], r) for a, r in zip(name, resname)], dtype=object)
    return Structure(
        coord=coord,
        name=name,
        resname=resname,
        chain=np.asarray(["A"] * n, dtype=object),
        resid=resid,
        icode=np.asarray([""] * n, dtype=object),
        element=element,
        record=np.asarray(["ATOM"] * n, dtype=object),
        box=box,
    )


def read(path) -> Structure:
    """Read by the file's extension, ignoring a .gz on the end."""
    path = str(path)
    stem = path[:-3] if path.endswith(".gz") else path
    if stem.endswith(".gro"):
        return read_gro(path)
    return read_pdb(path)


def make_whole(structure: "Structure") -> "Structure":
    """Reassemble molecules that the periodic box cut in half.

    GROMACS writes coordinates wrapped into the box atom by atom, so a lipid
    sitting on a boundary comes back as a piece at one edge and a piece at the
    other.  Anything that uses a molecule's center must put it back together
    first: the center of a cut molecule lands in the middle of the box, nowhere
    near either piece.  Moving a lipid by that center drives it into whatever
    is really there, which raises the Lennard-Jones energy to the point where
    the run cannot start.

    Each atom is brought to its nearest periodic image of the first atom of its
    residue.  That is exact as long as no molecule is longer than half the box.
    Below that the rule is ambiguous and it silently picks the wrong image: a
    32-lipid POPC patch is 32.8 A square, more than half of its lipids reach
    further than the 16.4 A that leaves, and tiling the result gave a 1.51 A
    contact where the patch itself has 2.68.  A molecule that was moved and
    still reaches past half the box is the case that cannot be trusted, so it
    stops here rather than in a minimization that will not converge.
    """
    if structure.box is None:
        raise ValueError("the structure has no box, so molecules cannot be made whole")
    starts = structure.residue_start
    if len(starts) == 0:
        return structure
    reference = structure.coord[starts][structure.residue_index]
    raw = structure.coord - reference
    delta = raw - structure.box * np.round(raw / structure.box)
    if np.abs(delta - raw).max() > 1e-9:
        # Per-residue extent of the reassembled molecule in the plane, in one
        # pass: reduceat over the residue boundaries rather than a loop, since
        # a tiled membrane has millions of atoms.
        high = np.maximum.reduceat(delta[:, :2], starts, axis=0)
        low = np.minimum.reduceat(delta[:, :2], starts, axis=0)
        bad = (high - low).max(axis=1) > 0.5 * structure.box[:2].min()
        if bad.any():
            raise ValueError(
                f"{int(bad.sum())} of {structure.n_residues} molecules reach further than "
                f"half the {structure.box[0]:.1f} by {structure.box[1]:.1f} A box and were "
                "cut by it, so there is no telling which side of the box each piece belongs "
                "on. Relax the patch in a box at least twice as wide as a lipid, which is "
                "about 60 A for a phospholipid, or about a hundred lipids."
            )
    return Structure(
        coord=reference + delta,
        name=structure.name,
        resname=structure.resname,
        chain=structure.chain,
        resid=structure.resid,
        icode=structure.icode,
        element=structure.element,
        record=structure.record,
        box=structure.box.copy(),
    )
