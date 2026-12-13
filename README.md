# A short mereological note

**What can divisions of places tell us about the parts of an extended whole?**

[Read the note](a-short-mereological-note.pdf) · [Mathematical companion](finite-reconstruction.pdf) · [Annotated references](references.md) · [Reproduce the checks](checks/README.md) · [Verification record](VALIDATION.md)

The world has property X here and lacks it there. In both claims the bearer is still the world. What additional observation entitles us to count another material part?

The note turns this question into an inverse problem. A cut succeeds when a part fills each side exactly. On three sites, every cut can fail both for a simple whole and for a compound with atoms at `ab` and `bc`. Learning that a part fills `ab` then forces that part to be an atom. This inference remains valid with any number of sites outside the pair, under the stated location assumptions.

The classification now also allows restricted qualitative access. If only unions of prescribed cells may be cut, atom locations need not respect those cells. The successful cuts determine observed blocks. If there are `r` observed blocks and `t` of them merge two or more qualitative cells, the possible numbers of atoms are **exactly every integer from `r` to `|X| − t`**. A sharper theorem gives the exact possible counts inside any specified occupied region. It includes the discrete result as a special case and separates hidden material structure from boundaries the qualitative tests cannot draw.

## Main results

| Question | Result | Source |
|---|---|---|
| What does a complete cut record determine? | Exactly which regions are forced or possible occupants, with the full interval of possible atom counts. The theorem permits arbitrary qualitative restrictions on the available cuts. | [Restricted cuts](source/observable-cuts.tex), [discrete case](source/inverse.tex) |
| What can a part's material remainder look like? | Every possible shared trace and every pair of atom counts are classified, with explicit constructions. | [One occupied side](source/oneside.tex) |
| Can several reports hold together? | A graph of report signatures gives feasibility and independent atom-type bounds. Negative answers cannot raise the least material rank. | [Positive reports](source/profiles.tex), [negative reports](source/signed.tex) |
| How many inventories fit a record? | Exact rank polynomials for arbitrary positive and negative reports, including restricted qualitative cuts. Mixed-record consistency is NP-complete and counting is #P-complete under parsimonious reductions. | [Counting](source/counting.tex), [restricted-cut count](source/observable-counts.tex) |
| How much overlap reveals the parts? | For cut blocks `C`, the sharp allowance per cover is `max_C max(|C|−2,0)` to identify the inventory and `sum_C max(|C|−2,0)` to exhibit every part. | [Recovery](source/recovery.tex) |
| How many exact-location questions identify a connected block? | Exactly `2^(n−1)−2` adaptive questions for `n≥3`. The fixed-question minimum is `2^n−n−2−floor(n/2)`. | [Adaptive queries](source/adaptive.tex), [fixed queries](source/fixed.tex) |
| What survives finer resolution? | Even a complete finite record permits an atomless refinement. The companion characterizes possible fine algebras and prescribed maps, including infinite and atomless old inventories. | [Refinement](source/refinement.tex), [fine algebras](source/refinement-algebras.tex), [arbitrary geography](source/arbitrary-geography.tex) |

The note develops the philosophical question, finite profile spaces, the inverse theorems and their limits. The companion gives the counting formulas, query bounds and refinement proofs. Its later sections contain the longer adaptive lower-bound arguments. The mathematical checks have a [claim-by-claim map](checks/README.md#what-is-checked).

## Assumptions and observation model

The basic finite model is a Boolean algebra of material parts with an exact-location map `E` into subsets of named sites. It satisfies

```text
E(0) = ∅,    E(1) = X,    E(p ∨ q) = E(p) ∪ E(q),
E(p) = E(q) implies p = q.
```

Equivalently, the atom locations cover the sites and each atom has a private site. Spatial intersection need not be material overlap: distinct atoms may be present at the same site while having no nonzero part in common. A material complement need not occupy the set complement of a location.

A qualitative test distinguishes places. An exact-location question supplies additional information about whether a region has an occupant. The latter is an idealized oracle; its answers do not follow from the topology alone. Atomicity conclusions concern this inventory at its stated resolution. The refinement results explain precisely how finer material structure can preserve the old record.

The Boolean algebra of successful cuts has established contact-algebra precedents. The reconstruction results concern the inventories compatible with its observed regions. The [annotated bibliography](references.md) records those dependencies. The first-order decision corollary ranges over arbitrary nontrivial Boolean algebras with freely chosen finer sites; it does not assert the same decision result for complete algebras only or for fixed finer geography.

## What remains open

Write `d(1)=d(2)=0` and `d(n)=2^(n−1)−2` for `n≥3`. The adaptive direct-sum conjecture asks whether the exact worst-case cost for every finite list of known blocks is `sum_i d(n_i)`, even when a question can cross several blocks.

The companion proves additivity for any two or three blocks and for four four-site blocks. Each additional three-site block always costs two. Thus a four-site and a five-site block cost twenty questions, and four four-site blocks cost twenty-four. The case `4,4,4,5` remains between thirty-one and thirty-two. A new bound shows that a thirty-one-question strategy must leave some block unused in one of its first five questions along the all-negative branch. The general conjecture remains open. Finite checks are evidence for their stated cases, not a proof of the unrestricted assertion.

## Reproduce

The checks use only the Python standard library. Python 3.12 is the reference environment.

```sh
make check
make check CHECK_ARGS="--quiet --log-dir build/verification"
```

The runner preserves assertions, uses a fixed hash seed, stops on failure and records the exact source hashes, commands and results. The full suite includes the 279,841-inventory four-block replay. The restricted-cut check independently compares 24,804 model/access combinations and 12,092 exact region spectra with the new formulas. See [the reproduction guide](checks/README.md) for scopes, dependencies and partial runs.

For a worked signed-record calculation:

```sh
python3 checks/check_signed.py --blocks abcde --yes abc abd --no ab --probe abe
```

With Tectonic installed, rebuild the figures and both papers:

```sh
make paper
```

The [source note](source/A_short_mereological_note.tex) and [source companion](source/Finite_reconstruction.tex) share their definitions and the restricted-cut theorem. Each PDF is replaced only after its complete build succeeds. The [GitHub workflow](.github/workflows/checks.yml) runs the full mathematical suite and retains its logs. Citation metadata is in [CITATION.cff](CITATION.cff); identify the repository commit when referring to computational checks.
