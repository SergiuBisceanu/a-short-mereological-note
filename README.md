# A short mereological note

The world has property X here and lacks it there. With property Y it is the other way round. In both sentences the subject is still the world. What entitles me to count a second bearer?

Write `p @ x` when part `p` is present at site `x`. Across a row we see all the sites one atom reaches. Down a column we see all the atoms present at one site.

Consider three sites. All three cuts fail. This is compatible with a single indivisible whole, but also with two atoms that meet at the middle site. If a part fills exactly two of the three sites, the failed cuts force that part to be an atom. The same inference holds however many sites lie outside the pair.

[Read the paper](a-short-mereological-note.pdf) · [TeX source](source/A_short_mereological_note.tex) · [Mathematical companion](finite-reconstruction.pdf) · [Checks](checks)

The note follows the question from a Leibnizian reading of Evans on identity and the stability of inequality to exact location, the two invariants, and the general theorem on an occupied region. The appendix compares thirteen topological conditions and extends the atom counts to clopen locations. The companion characterizes the algebras of parts that fit a prescribed map of finer sites to old ones. The old inventory and the fine algebra may both be infinite or atomless. In the three-site compound, a common part of the occupants at `ab` and `bc` becomes possible exactly when `b` resolves into at least three places. For a finite partial record and freely chosen finer sites it also decides which first-order claims about the named parts survive every compatible refinement.

Learning a four-site block costs six adaptive questions and learning a five-site block costs fourteen. Even when a question can cross the cut, the two together cost twenty. The costs add for any two or three block sizes, and any number of extra three-site blocks each costs two more questions. The remaining conjecture asks whether the costs add for arbitrarily many blocks. Its first unsettled case is four four-site blocks, where the bounds are twenty-three and twenty-four.

The finite checks cover all 5,543 inventories on the four- and five-site pair. A separate decision-tree calculation rules out seventeen questions on the 12,167 inventories of three four-site blocks. Run both with `make check`.
