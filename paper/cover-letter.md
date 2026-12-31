# Cover letter

Nothing in it is unsettled except Cayson's word on the line that says both authors have
approved the submission.

The Zenodo record is a draft with a reserved DOI, as we did for the last two submissions. It
publishes at acceptance. Reviewers who want the archived copy rather than the repository can
use the preview link, which is not in this file because the repository is public; it is in
`paper/.zenodo-preview-link` on the working copy.

The preprint DOI was checked against doi.org and resolves. The letter says plainly that the
preprint describes a different method, since the title and the method both changed in the
rewrite and an editor who looks it up should not have to work that out.

The statement that both authors have approved the submission is standard and required, so it
needs Cayson's word before this goes.

---

Dear Editors,

We are submitting "MembraneBuilder: large lipid bilayers built by tiling one equilibrated
patch" for consideration as an Applications Note in Structural bioinformatics.

Cryo-electron tomography now resolves molecular machines tens of nanometers across inside
intact cells, and simulating one of them together with its membrane takes a bilayer of tens of
thousands of lipids. On this size problem the established membrane builders are inadequate.
CHARMM-GUI will not take a system over three million atoms. The programs that pack with PACKMOL
will place lipids at that scale, but packing them to the density of a real bilayer leaves
overlapping atoms that crash energy minimization, and spacing them out to avoid the overlaps
leaves the bilayer below its natural density, where holes open as it equilibrates.

MembraneBuilder equilibrates one small patch at constant pressure and then repeats it
periodically over the simulation cell. The patch spent its equilibration surrounded by its own
periodic images, so the copies meet exactly where they join, and the area per lipid is the one
the run settled on rather than one supplied in advance. A patch is equilibrated once per
composition, an hour or two on one GPU. After that a membrane of more than ten million atoms is
laid down in under two seconds, ready to run.

We tested the program on 1,000 structures drawn at random from the Orientations of Proteins in
Membranes database, each with a membrane sized to its own footprint. The program builds flat
bilayers, and 983 of the 1,000 entries have a flat reference membrane. All 983 built with no
contact closer than the equilibrated patch's own, no lipid inside the carving cutoff, and the
atom count in the file equal to the count reported. The other 17 are modeled in curved
membranes, which is not what the program builds, and it stops on 13 of them and reports that
the protein is not in the membrane. We ship the structure list, the scripts and the results
with the software, so a reader can repeat the sweep rather than take the number on trust.

The software is available at github.com/glwhart/MembraneBuilder under the MIT license. It is
written in Python with NumPy and SciPy, and its tests run on Python 3.10 through 3.13. Release
v1.0.0, the version this note describes, is tagged there and archived on Zenodo under doi
10.5281/zenodo.25841682, which we publish on acceptance so that the archived copy is the
accepted one. The code itself is public now at the tagged release, so a reviewer need not wait
for the archive.

An earlier version of this work is posted on bioRxiv as "MembraneBuilder: High-speed membrane
construction for large molecular dynamics simulations" (doi 10.1101/2025.11.20.689436). The
method it describes is not the one in this note. We replaced it, and the title has changed with
it. The manuscript is not under consideration at another journal, and both authors have
approved this submission. We declare no competing interests.

Thank you for considering our note.

Sincerely,

Gus L. W. Hart
Professor, Department of Physics and Astronomy
Brigham Young University, Provo, UT 84602
gus.hart@byu.edu
