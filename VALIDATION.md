# Verification record — 13 December 2026

The complete 23-script suite passed in **266.864 seconds** on Python 3.12.16.
Every script exited with status zero. The runner verified that its check-source
hashes remained unchanged throughout the run.

[Machine-readable record and source hashes](validation/2026-12-13-summary.json) · [Complete check output](validation/2026-12-13-checks.txt) · [PDF build log](validation/2026-12-13-build.txt)

This revision starts from commit `94fbc9318e2a7204c06faba1513be841390bd1f1`.
The recorded Git revision is that base commit with the reported working-tree
changes. The SHA-256 values in the record identify the exact checked scripts.
The two new theorems have written proofs in the papers. These computations
independently check the stated finite ranges; they do not prove the infinite
extensions or settle the adaptive direct-sum conjecture.

## Coverage of the additions

| Result | Independent verification |
|---|---|
| Reconstruction with restricted qualitative cuts | All 522 inventories through five sites, 75 qualitative partitions, 24,804 model/access combinations and 12,092 exact region spectra |
| Finite partitions give the same cut algebra | 168,439 supported partition tests |
| Restricted-cut counting formulas | The rank polynomials for every checked region, plus all 16,180 one-positive/one-negative records through four sites, including inconsistent records |
| Negative-prefix weight formula | All 496 local trace averages from actual deletion-star inventories on four through eight sites |
| Alphabet-grid inequality used by the new bound | Exact minimax depth and independently minimized cylinder-cover weight for all 844 nonempty survivor sets on four small grids |
| Four unequal blocks | All 320 centre assignments for five joint deletion questions, giving exactly `375/512 < 3/4` |
| Support restriction | Integer and rational verification of the logarithmic cutoff through 128 blocks, with the general inequality proved in the text |

The original 21-script baseline also passed before the changes, in 260.799
seconds. The final run preserves every original command and verification
argument. It includes the depth-24 certificate on 279,841 inventories for four
four-site blocks, with its prerequisite auxiliary games.

## Build and presentation

Tectonic 0.17.0 rebuilt all seven figures and both papers. The note has **10
pages** and the companion **30 pages**. The build log reports no errors,
warnings, undefined references, overfull boxes or missing characters. Every
page was rendered and reviewed, with the new theorem and bound inspected at
larger scale. The source retains the existing typography. The companion's
bibliography spacing was adjusted to avoid a final page containing only a
reference.

The record includes SHA-256 hashes of both final PDFs. `git diff --check`
passes. The check runner was also exercised with optimized Python and an
intentional failing child process: it rejected disabled assertions, recorded
the failure and stopped before the next check.

## Limits that remain explicit

The general adaptive direct-sum conjecture remains open. For block sizes
`4,4,4,5`, the optimum remains either 31 or 32 questions. The new proposition
restricts any potential saving strategy rather than resolving this gap.

The first-order decision corollary ranges over arbitrary nontrivial Boolean
algebras with freely chosen finer sites. It does not assert the same decision
result for complete algebras only or for prescribed finer geography.

Use the [reproduction guide](checks/README.md) to rerun the full suite. The
GitHub workflow performs an independent CI run and retains its own evidence;
its result is separate from the local run recorded here.
