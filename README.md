# A short mereological note

Sergiu Alexandru Bîsceanu

[Read the six-page paper](a-short-mereological-note.pdf) · [LaTeX source](source/A_short_mereological_note.tex) · [Annotated references](references.md)

Pick two of three sites. Could a part occupy exactly that pair? Even if all three nontrivial cuts fail, the pair may have an occupant. If it does, that part must be indivisible and must share exactly one site with the only other atom. Theorem 1 gives the possible occupants and their atom counts for any region, assuming finite Boolean parts, distinct exact locations, and fusion by union.

**What does the logic remember?** The combinatorial (space)invariant, `CoINV[X]`, records the families of profiles with a common extension. Its maximal families are called facets. The logical (space)invariant, `LoINV[X]`, records which stable propositions are decidable. A stable proposition chooses facets. A decidable one chooses whole connected components. Theorem 3 shows that the abstract inclusion remembers exactly how many facets lie in each component. Their sizes and intersections can vary.

**What lets us go backwards?** Keep the truth set of each maximal proper stable proposition on the full set of profiles. Each such proposition omits one facet, and the profiles where it fails to hold are exactly that facet. In Figure 3 the choice `101` holds at the two outer sites in both wholes. What remains is an edge in the simple and a triangle in the compound.

With two copies, one shared site per cover suffices to identify every part. The fusion of one atom from each compound block takes two shared sites to appear on a cover. Theorem 6 gives the sharp overlap bounds for both tasks.

## Build the paper

Run these commands at the repository root with GNU Make, Tectonic (tested with 0.17.0), and Python 3. The first TeX build may download its package bundle. The checks use only the Python standard library.

```sh
make paper
make check
```

`make paper` rebuilds the four vector figures and writes the [public PDF](a-short-mereological-note.pdf). Edit the manuscript through [its main TeX file](source/A_short_mereological_note.tex), which loads the section files and defines their macros. To edit a figure, change its [TikZ drawing](source/figures/) and run `make paper`. The figure fonts and their licence are [included here](source/fonts/).

## What the checks cover

- [Profile spaces](checks/check_invariants.py) checks both directions of Theorem 3 on every labelled nonempty finite T₀ space through four points and its enumerated incidence spaces. It also checks every row of Figure 3 and examples where omitting one coatom hides a change in a facet.
- [Disjoint cuts](checks/check_cuts.py) enumerates faithful Boolean inventories on one through five discrete sites, checking possible occupants, atom counts, and least overlaps for a given occupied region.
- [Overlapping covers](checks/check_overlap_recovery.py) compares the overlap needed to identify an inventory with the overlap needed to exhibit each part, including the two-copy example.
