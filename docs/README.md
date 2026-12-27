# FPGA-RISC Technical Reference

[Read the PDF](FPGA-RISC-Technical-Reference.pdf) or open the [LaTeX entry point](document.tex). The English manual covers architecture, all 37 explicit decoder cases, registers, the ALU, control, memory, stack, RTL, the assembler, programming examples, verification and development limits.

## Build

Use GNU Make and a TeX Live installation with LuaLaTeX, latexmk and Biber on PATH. The manual uses the standard LuaLaTeX fonts and packages plus babel (English), fontspec, microtype, geometry, titlesec, fancyhdr, caption, needspace, booktabs, tabularx, longtable, siunitx, etoolbox, amsmath, listings, hyperref, cleveref, TikZ, PGFPlots and biblatex. Use Biber and biblatex from the same TeX distribution. The build is local and disables shell escape.

From the repository root:

```sh
make -C docs pdf
```

The build copies `docs/build/document.pdf` to `docs/FPGA-RISC-Technical-Reference.pdf`. The latter is the version intended for publication. The flag register listing is read from the adjacent repository source tree. If your TeX installation's font cache is read-only, set `TEXMFCACHE` to a writable directory and retry. After a failed build, `make -C docs clean` clears the LaTeX intermediates.

## Verify the technical evidence

```sh
python3 docs/data/check_evidence.py
```

This checks the original Python assembler and the committed waveform using the standard library. The [source evidence map](data/source-evidence.md) identifies the files and code locations backing the manual. The VCD plots use settled signal snapshots in `data/timing-call.dat` and `data/timing-halt.dat`, with simulation time in nanoseconds. Both are derived from `src/cpu_waves.vcd` at baseline `580ba3f`. The simulation appendix gives commands for making a fresh run when Icarus is available.

## Maintain the document

Update `metadata.tex` and the revision history in `document.tex` for a new revision. Chapter sources are in `chapters/`. Bit-field and signal figures are in `figures/`, and opcode table rows are in `data/isa-*.tex`. Keep source references pinned to the reviewed revision. Update the baseline and verify line anchors together.

The document adapts the author's FPGA and Digital Hardware Reference Manual starter and the generic layout, tables, listings and diagram conventions of LaTeX Documentation Kit 0.1.0. The personal class and selected generic helpers are local to this manual. The upstream kit has no general redistribution license in its tree, and this adaptation includes no company artwork, private templates or unrelated assets. The unmodified Liberation Sans font files carry the bundled [SIL Open Font License and copyright notices](framework/fonts/LICENSE.txt). Latin Modern Mono is supplied by TeX Live.
