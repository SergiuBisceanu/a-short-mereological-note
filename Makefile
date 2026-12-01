TECTONIC ?= tectonic
PYTHON ?= python3
SOURCE_DATE_EPOCH ?= 1795804958
export SOURCE_DATE_EPOCH

PAPER := a-short-mereological-note.pdf
COMPANION := finite-reconstruction.pdf
FIGURES := exact-locations diagonal-witness stable-lifts occupied-side two-copies site-refinement common-part
FIGURE_PDFS := $(addprefix source/figures/,$(addsuffix .pdf,$(FIGURES)))

.PHONY: paper figures check $(FIGURES) FORCE

paper: $(PAPER) $(COMPANION)

figures: $(FIGURE_PDFS)

$(FIGURES): %: source/figures/%.pdf

$(PAPER): source/A_short_mereological_note.tex $(FIGURE_PDFS) FORCE
$(COMPANION): source/Finite_reconstruction.tex $(FIGURE_PDFS) FORCE
$(FIGURE_PDFS): source/figures/%.pdf: source/figures/%.tex FORCE

# Publish each file only after its complete TeX build succeeds.
$(PAPER) $(COMPANION) $(FIGURE_PDFS):
	@set -eu; \
	build_dir=$$(mktemp -d "$(@D)/.tectonic.XXXXXXXX"); \
	trap 'rm -rf "$$build_dir"' 0; \
	$(TECTONIC) --outdir "$$build_dir" "$<"; \
	mv -f "$$build_dir/$(notdir $(basename $<)).pdf" "$@"

check:
	$(PYTHON) checks/check_invariants.py
	$(PYTHON) checks/check_clopen_spectrum.py
	$(PYTHON) checks/check_cuts.py
	$(PYTHON) checks/check_overlap_recovery.py
	$(PYTHON) checks/check_refinement.py
	$(PYTHON) checks/check_refinement_algebras.py
	$(PYTHON) checks/check_fixed_geography.py
	$(PYTHON) checks/check_general_geography.py
	$(PYTHON) checks/check_pointed.py
	$(PYTHON) checks/check_profiles.py
	$(PYTHON) checks/check_signed.py --verify
	$(PYTHON) checks/check_queries.py
	$(PYTHON) checks/check_adaptive.py --max-sites 7
	$(PYTHON) checks/check_adaptive_strategy.py
	$(PYTHON) checks/check_adaptive_product.py
	$(PYTHON) checks/check_adaptive_triple.py
	$(PYTHON) checks/check_transcript_costs.py
	$(PYTHON) checks/check_negative_deletion_pair.py
	$(PYTHON) checks/check_four_auxiliary.py
	$(PYTHON) checks/check_adaptive_four.py
	$(PYTHON) checks/adaptive_upper_bounds.py
