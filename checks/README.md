# Reproducing the mathematical checks

Run the complete suite from the repository root:

```sh
make check
```

The checks use Python's standard library and exact integer arithmetic. Python
3.12 is the CI reference environment. No Python packages need to be installed.
`make check` runs every registered check sequentially in a fresh process, with
assertions enabled and `PYTHONHASHSEED=0`. It stops on the first failure. The
order preserves the finite lemmas used by the later adaptive replays.

To retain the evidence and see concise progress:

```sh
make check CHECK_ARGS="--quiet --log-dir /tmp/mereology-checks"
```

That directory receives one log per script and `summary.json`, including the
Python version, Git revision and working-tree status, SHA-256 hashes of all
check sources, exact commands, exit codes and elapsed times. The summary is
updated after each script. If the check-source hashes differ between the
start and end of the run, it fails instead of reporting a complete verification.

Do not use `python -O`, `python -OO` or `PYTHONOPTIMIZE`: these remove the
assertions and can skip the proof searches themselves. The runner rejects
such an invocation. This matters when running a script directly too.

## What is checked

The scripts compare finite constructions, formulas and decision procedures
with enumerated models. Their ranges are explicit below and in their output.
The general theorems, including the infinite and atomless cases, require the
proofs in the papers. Finite enumeration does not establish those extensions
or resolve the remaining direct-sum conjecture.

| Check | Subject and scope | Main source |
|---|---|---|
| `check_invariants.py` | Diagonal, facets, stable opens, clopens and incidence reconstruction on all 242 labelled finite T0 spaces through four sites | [facets](../source/facets.tex), [occupants](../source/occupants.tex) |
| `check_clopen_spectrum.py` | One-side atom-count spectrum on all 7,331 labelled spaces through five points, including nondiscrete spaces | [one-side theorem](../source/oneside.tex), [topological appendix](../source/separation-appendix.tex) |
| `check_cuts.py` | Exact-location answers, omissions, pair tests, overlapping covers and reconstruction on all 522 inventories through five sites, with additional two-block cases | [recovery](../source/recovery.tex), [small records](../source/smallrecords.tex) |
| `check_overlap_recovery.py` | Sharp overlap budgets for identifying inventories and exhibiting their parts | [recovery](../source/recovery.tex), [material conclusion](../source/material-conclusion.tex) |
| `check_refinement.py`, `check_refinement_algebras.py` | Record-preserving refinements, named-part types, multiplicities and their explicit witnesses through five fine sites | [refinement](../source/refinement.tex), [refinement algebras](../source/refinement-algebras.tex) |
| `check_fixed_geography.py`, `check_general_geography.py` | Prescribed fibres, private columns, witness allocations and both fusion laws; finite instances of the general location theorems | [fixed geography](../source/fixed-geography.tex), [arbitrary geography](../source/arbitrary-geography.tex) |
| `check_pointed.py`, `check_profiles.py` | An occupied region, simultaneous positive observations, atom types and exact inventory counts | [inverse construction](../source/inverse.tex), [profiles](../source/profiles.tex), [counting](../source/counting.tex) |
| `check_signed.py --verify` | Positive and negative records, conditional counts, down-set property and the CNF counting reduction; independent direct enumeration for small records | [signed records](../source/signed.tex) |
| `check_queries.py` | Fixed panels of exact-location questions, minimal obstructions and identifying panels through six sites | [fixed questions](../source/fixed.tex) |
| `check_adaptive.py --max-sites 7` | Constructed decision trees, replay on every connected inventory through seven sites and exact small two-block minimax | [adaptive questions](../source/adaptive.tex) |
| `check_adaptive_strategy.py`, `adaptive_upper_bounds.py` | Oracle-only reconstruction through seven sites; separate checks of the analytic branch bounds for 4–64 sites | [adaptive questions](../source/adaptive.tex), [five-site proof](../source/five-site-proof.tex) |
| `check_adaptive_product.py` | The 4+5 lower bound on 5,543 product inventories, with the punctured-grid cases | [adaptive questions](../source/adaptive.tex) |
| `check_adaptive_triple.py` | Lower-bound replay for three four-site blocks and exact minimax for three punctured squares | [three blocks](../source/three-blocks.tex) |
| `check_transcript_costs.py` | Minimum transcript lengths for all 225 nonempty rectangles on 3+3 sites and the paid six-block example | [cost of corners](../source/cost-of-corners.tex) |
| `check_negative_deletion_pair.py`, `check_four_auxiliary.py`, `check_adaptive_four.py` | The prerequisite negative-pair and label games, followed by the four-block lower-bound replay | [four blocks](../source/four-blocks.tex) |
| `check_observable_cuts.py` | Arbitrary qualitative access: the incidence formula, sharp occupied-region spectra, finite-label equivalence and partition-Möbius counts on all 522 inventories through five sites and all qualitative partitions | [observable cuts](../source/observable-cuts.tex), [observable counts](../source/observable-counts.tex) |
| `check_negative_prefix.py` | Expected cylinder weights of negative prefixes and necessary restrictions on strategies that could save a question | [negative prefixes](../source/negative-prefix.tex) |

Useful independent count checks are the connected-inventory totals
`4, 23, 241, 3732, 83987` on 3–7 sites and the corresponding adaptive costs
`2, 6, 14, 30, 62`. The unrestricted inventory totals on 1–5 sites are
`1, 2, 8, 49, 462`. A connected inventory has no nontrivial successful cut.
The observable-cut check covers 24,804 model/access combinations, 12,092 exact
region spectra, 168,439 supported finite partitions, and 16,180 records with
at most one positive and one negative exact-location condition.
The negative-prefix check compares 496 trace averages with actual deletion
stars, solves all 844 nonempty survivor sets on four small alphabet grids,
and checks the 320 centre assignments in the four-block example using exact
rational weights.

## Reading the adaptive certificates

The later lower-bound scripts are replays using the stated mathematical
lemmas, rather than a single unrestricted minimax computation. A `True`
result certifies the requested lower bound. Exhausting a lookahead limit
returns `False`, which can mean that this search found no certificate.

For the four-block result, the proof chain is:

1. `check_adaptive.py` checks the local four-site cost and the two-block
   cost, while `check_adaptive_product.py` checks the mixed 4+5 case.
2. `check_adaptive_triple.py` replays the depth-18 three-block certificate.
3. `check_negative_deletion_pair.py` checks that the 448 inventories left
   by a joint deletion negative still require twelve questions.
4. `check_four_auxiliary.py` verifies the three-label and restricted
   two-label auxiliary games, of depths fourteen and thirteen.
5. `check_adaptive_four.py` uses those results and the analytic restrictions
   in the companion to certify depth twenty-four for four four-site blocks.

The last game contains 279,841 inventories and 14,640 nonconstant questions.
The replay represents product states and exclusions compactly and reduces
questions by the site and block symmetries justified in the code and proof.
Running its script alone does not rerun the preceding certificates.

To inspect commands or rerun a particular calculation:

```sh
make check-list
python3 checks/run_checks.py --only check_transcript_costs --quiet
python3 checks/check_signed.py --blocks abcde --yes abc abd --no ab --probe abe
```

`--only` is an explicitly partial run and does not add prerequisite scripts.
For a complete reproduction use `make check`. Add any new `check_*.py` to
`CHECKS` in `run_checks.py`, with its verification arguments, before its
dependent replays. The runner rejects unregistered or missing check scripts.

## Building the papers

The current preamble loads Latin Modern, and the folio style selects Palatino
text and mathematics through `mathpazo` for the papers. The standalone figures
use the Garamond fonts included in `source/fonts`. With Tectonic installed:

```sh
tectonic --version
make paper
```

`make paper` builds the seven standalone figures and both papers. `make
figures` builds the figures alone. The Makefile fixes `SOURCE_DATE_EPOCH` and
replaces each PDF only after its complete build succeeds. For byte-for-byte
comparison, retain the same Tectonic version and TeX bundle as well as these
sources and fonts. The first Tectonic build can need network access to fill
its TeX bundle cache. Tectonic 0.17.0 is available in the reference workspace.

The GitHub workflow runs the complete mathematical suite on Python 3.12 and
retains its logs and JSON summary. PDF compilation remains a separate build.
