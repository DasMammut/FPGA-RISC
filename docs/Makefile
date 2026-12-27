.PHONY: pdf clean

pdf:
	latexmk document.tex
	cp build/document.pdf FPGA-RISC-Technical-Reference.pdf

clean:
	latexmk -C document.tex
