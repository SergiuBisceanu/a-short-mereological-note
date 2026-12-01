# A short mereological note

The world has property X here and lacks it there. With property Y it is the other way round. In both sentences the subject is still the world. What entitles me to count a second bearer?

Write `p @ x` when part `p` is present at site `x`. Across a row we see all the sites one atom reaches. Down a column we see all the atoms present at one site.

Consider three sites. All three cuts fail. This is compatible with a single indivisible whole, but also with two atoms that meet at the middle site. If a part fills exactly two of the three sites, the failed cuts force that part to be an atom. The same inference holds however many sites lie outside the pair.

[Read the paper](a-short-mereological-note.pdf) · [TeX source](source/A_short_mereological_note.tex) · [Mathematical companion](finite-reconstruction.pdf) · [Checks](checks)

The note follows the question from a Leibnizian reading of Evans on identity and the stability of inequality to exact location, the two invariants, and the general theorem on an occupied region. The appendix compares thirteen topological conditions and extends the atom counts to clopen locations. The companion characterizes the algebras of parts that fit a prescribed map of finer sites to old ones. The old inventory and the fine algebra may both be infinite or atomless. In the three-site compound, a common part of the occupants at `ab` and `bc` becomes possible exactly when `b` resolves into at least three places. For a finite partial record and freely chosen finer sites it also decides which first-order claims about the named parts survive every compatible refinement.

Learning a four-site block costs six adaptive questions and learning a five-site block costs fourteen. Even when a question can cross the cut, the two together cost twenty. The costs add for any two or three block sizes. Four four-site blocks take exactly twenty-four questions. Each extra three-site block always costs two more. Conjecture 1 in both papers asks whether the costs add for every finite list. If so, separate inquiries always attain the best worst-case budget. A counterexample would give a setting where asking about both sides of a cut guarantees a saving. The bounds for blocks of sizes 4, 4, 4, 5 are thirty-one and thirty-two.

The companion also gives the exact cost of reaching a specified record when the surviving inventories form a product. For any two blocks of at least four sites, ask whether one specified deletion in each has an occupant. After a negative answer, the worst case still costs the full sum for both blocks. In six three-site blocks, four answers can leave three independent squares, each missing one corner. Five further questions then suffice, though the worst case from the full six blocks is twelve.

`make check` runs the reconstruction checks. The four-block lower bound uses the 448-inventory two-block check in `checks/check_negative_deletion_pair.py`, the two auxiliary games in `checks/check_four_auxiliary.py`, and the four-block replay in `checks/check_adaptive_four.py`. The last check covers all 279,841 inventories and all 14,640 nonconstant opening questions up to their stated symmetries.
