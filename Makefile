TECTONIC ?= tectonic
PYTHON ?= python3
SOURCE_DATE_EPOCH ?= 1795804958
export SOURCE_DATE_EPOCH

PAPER := a-short-mereological-note.pdf
FIGURES := exact-locations diagonal-witness stable-lifts two-copies
FIGURE_PDFS := $(addprefix source/figures/,$(addsuffix .pdf,$(FIGURES)))

.PHONY: paper figures check $(FIGURES) FORCE

paper: $(PAPER)

figures: $(FIGURE_PDFS)

$(FIGURES): %: source/figures/%.pdf

$(PAPER): source/A_short_mereological_note.tex $(FIGURE_PDFS) FORCE
$(FIGURE_PDFS): source/figures/%.pdf: source/figures/%.tex FORCE

# Publish each file only after its complete TeX build succeeds.
$(PAPER) $(FIGURE_PDFS):
	@set -eu; \
	build_dir=$$(mktemp -d "$(@D)/.tectonic.XXXXXXXX"); \
	trap 'rm -rf "$$build_dir"' 0; \
	$(TECTONIC) --outdir "$$build_dir" "$<"; \
	mv -f "$$build_dir/$(notdir $(basename $<)).pdf" "$@"

check:
	$(PYTHON) checks/check_invariants.py
	$(PYTHON) checks/check_cuts.py
	$(PYTHON) checks/check_overlap_recovery.py
