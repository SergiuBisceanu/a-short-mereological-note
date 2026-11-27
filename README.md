# A short mereological note

Sergiu Alexandru Bîsceanu

A cut asks whether both sides are the exact locations of parts. On three sites a simple whole and a compound can give the same answer to every cut. Those answers still force any part occupying exactly two sites to be indivisible.

The paper characterizes which regions must be occupied, which could be occupied, and how many atoms an occupant can have given the complete cut record. Under the stated finite Boolean assumptions, the record determines every part exactly when each minimal nonempty successful side has at most two elementary sites. The final theorem gives the least overlap needed to identify all the parts and the least needed to exhibit each one on a cover.

[Read the paper (PDF)](a-short-mereological-note.pdf) · [LaTeX source](source/A_short_mereological_note.tex) · [Notes on the references](references.html)

## Reproducing the paper

From the root of the repository, run

    tectonic source/A_short_mereological_note.tex

The result is written next to the main TeX file. The manuscript also uses standard pdfLaTeX packages. The two vector figures are included in the source. To edit them, change the corresponding TikZ drawing, then rebuild that figure and the manuscript.

    tectonic source/figures/exact-locations.tex
    tectonic source/figures/stable-lifts.tex
    tectonic source/A_short_mereological_note.tex

The text and mathematics use Latin Modern. The figures use EB Garamond and Garamond Math. Their font files and licence are in [source/fonts](source/fonts/).

## Finite checks

The proofs are in the paper. These independent enumerations use Python 3 and its standard library.

    python3 checks/check_invariants.py
    python3 checks/check_cuts.py
    python3 checks/check_overlap_recovery.py

The first program checks the facet correspondence, the closure of the diagonal, and the atoms recovered by stable lifts on every labelled nonempty finite T₀ space through four sites. The second enumerates all faithful Boolean inventories on one to five discrete sites and checks exact occupancy, the possible atom counts, and least covering partners. The third compares the least overlap needed to identify an inventory with the least needed to exhibit every part, including the example of two three-site blocks.
