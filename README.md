# A short mereological note

Sergiu Alexandru Bîsceanu

What can all the cuts of a whole tell us about the occupant of a chosen region? A cut reports whether both sides are exactly occupied. On three sites those answers can leave open whether a pair has an occupant, yet settle that any such part is indivisible and must share exactly one site with the only other atom.

For a finite Boolean mereology with distinct exact locations and fusion represented by union, the paper characterizes which regions must or may have an occupant and gives every possible atom count.

For a finite space of profiles, the combinatorial invariant $\operatorname{CoINV}[X]$ records which profiles have a common extension. The logical invariant $\operatorname{LoINV}[X]$ records the inclusion of decidable into stable propositions. Theorem 3 computes the second from the first. A stable proposition chooses any facets. It is decidable exactly when it chooses whole connected components. In the incidence space over named discrete sites, those components are the cut blocks and their unions are exactly the successful sides. Figure 3 works out the same choice of two facets for the simple and the compound.

Two copies of the three-site example then separate knowing a part from seeing it on a side. One shared site per cover suffices to determine the entire inventory, yet the fusion of one atom from each compound block needs two shared sites to appear. Theorem 6 gives the sharp bounds for both tasks on any given disjoint-cut record.

[Read the paper (PDF)](a-short-mereological-note.pdf) · [LaTeX source](source/A_short_mereological_note.tex) · [Notes on the references](references.html)

## Reproducing the paper

From the root of the repository, run

    tectonic source/A_short_mereological_note.tex

The result is written next to the main TeX file. The manuscript also uses standard pdfLaTeX packages. All four vector figures are included in the source. To edit one, change its TikZ drawing, then rebuild it and the manuscript.

    tectonic source/figures/exact-locations.tex
    tectonic source/figures/diagonal-witness.tex
    tectonic source/figures/stable-lifts.tex
    tectonic source/figures/two-copies.tex
    tectonic source/A_short_mereological_note.tex

The text and mathematics use Latin Modern. The figures use EB Garamond and Garamond Math. Their font files and licence are in [source/fonts](source/fonts/).

## Finite checks

The proofs are in the paper. These independent enumerations use Python 3 and its standard library.

    python3 checks/check_invariants.py
    python3 checks/check_cuts.py
    python3 checks/check_overlap_recovery.py

The first program checks the inverse-image formula for the two invariants, the closure of the diagonal, and the atoms recovered by stable lifts on every labelled nonempty finite T₀ space through four sites. It also checks the two truth sets for the facet choice $110$ in Figure 3. The second enumerates all faithful Boolean inventories on one to five discrete sites and checks exact occupancy, the possible atom counts, least covering partners, and minimum overlap for a given occupied region. The third compares the least overlap needed to identify an inventory with the least needed to exhibit every part, including the example of two three-site blocks.
