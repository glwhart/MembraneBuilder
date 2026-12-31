#!/usr/bin/env python3
"""Download the structures in opm_sample.tsv from the OPM database.

The list is the sample the paper reports, so that the sweep can be repeated
without drawing a new one. To draw a new one instead, pass --sample N, which
asks the database for everything it has and takes N of them at random.

    python3 validation/fetch.py struct/
    python3 validation/fetch.py struct/ --sample 200 --seed 11

Each file is a PDB with the protein already oriented along the membrane normal
and its bilayer midplane at z = 0, and with dummy beads named DUM marking the
two leaflet boundaries. build.py strips those before building.
"""
import argparse
import json
import random
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LISTING = "https://opm-back.cc.lehigh.edu/opm-backend/primary_structures?pageSize=500&pageNum=%d"
STRUCTURE = "https://opm-assets.storage.googleapis.com/pdb/%s.pdb"


def everything():
    """Every primary structure the database lists, as (id, name)."""
    out, page = [], 0
    while True:
        with urllib.request.urlopen(LISTING % page, timeout=120) as response:
            body = json.load(response)
        out += [(o["pdbid"].lower(), (o.get("name") or "").replace("\t", " "))
                for o in body["objects"]]
        if body["page_end"] >= body["total_objects"]:
            return out
        page += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("into", type=Path, help="directory to download into")
    ap.add_argument("--sample", type=int, help="draw this many at random instead of using the list")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--list", type=Path, default=HERE / "opm_sample.tsv")
    ap.add_argument("--pause", type=float, default=0.2, help="seconds between downloads")
    args = ap.parse_args()

    if args.sample is None:
        wanted = [tuple(line.rstrip("\n").split("\t", 1)) for line in open(args.list)]
    else:
        listed = everything()
        print(f"the database lists {len(listed)} entries")
        random.seed(args.seed)
        wanted = random.sample(listed, min(args.sample, len(listed)))

    args.into.mkdir(parents=True, exist_ok=True)
    kept, missed = [], []
    for k, (tag, name) in enumerate(wanted, 1):
        out = args.into / f"{tag}.pdb"
        if out.exists():
            kept.append((tag, name))
            continue
        try:
            urllib.request.urlretrieve(STRUCTURE % tag, out)
            kept.append((tag, name))
        except Exception as trouble:
            missed.append(tag)
            print(f"  {tag}: {trouble}", flush=True)
        time.sleep(args.pause)
        if k % 50 == 0:
            print(f"  {k}/{len(wanted)}", flush=True)
    print(f"{len(kept)} of {len(wanted)} in {args.into}" + (f", missed {missed}" if missed else ""))


if __name__ == "__main__":
    main()
