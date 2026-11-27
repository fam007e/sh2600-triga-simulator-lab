TEX = SH2600_Reactor_Simulator_Report.tex
PDF = SH2600_Reactor_Simulator_Report.pdf

.PHONY: all figures pdf clean

all: figures pdf

figures:
	MPLCONFIGDIR=/tmp python3 generate_all_figures.py

pdf:
	pdflatex -interaction=nonstopmode $(TEX)
	pdflatex -interaction=nonstopmode $(TEX)
	cp $(PDF) ../$(PDF)
	$(MAKE) clean

clean:
	rm -f *.aux *.log *.out *.toc *.synctex.gz
