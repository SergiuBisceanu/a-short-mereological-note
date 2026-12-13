TECTONIC ?= tectonic
PYTHON ?= python3
CHECK_ARGS ?=
SOURCE_DATE_EPOCH ?= 1795804958
export SOURCE_DATE_EPOCH

PAPER := a-short-mereological-note.pdf
COMPANION := finite-reconstruction.pdf
FIGURES := exact-locations diagonal-witness stable-lifts occupied-side two-copies site-refinement common-part
FIGURE_PDFS := $(addprefix source/figures/,$(addsuffix .pdf,$(FIGURES)))

.PHONY: paper figures check check-list $(FIGURES) FORCE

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
	$(PYTHON) checks/run_checks.py $(CHECK_ARGS)

check-list:
	$(PYTHON) checks/run_checks.py --list
