# FPGA-RISC

**Custom 16-bit processor architecture in Verilog**

FPGA-RISC is a personal processor design with a custom instruction set, separate instruction and data memories, and a RAM-backed stack. A Python assembler translates the project's assembly syntax into a binary-text ROM image. The repository includes Verilog testbenches and archived Icarus simulation traces.

## Technical reference

[**FPGA-RISC – Processor Architecture and Technical Reference Manual (PDF)**](docs/FPGA-RISC-Technical-Reference.pdf) · 25 A4 pages · Revision 1.0

The 13-chapter manual covers the datapath, instruction formats, all 37 explicit decoder cases, 27 reserved encodings, the assembler, and archived waveform checks. [LaTeX source](docs/document.tex) · [Build guide and source evidence](docs/README.md)

## Architecture

![Processor datapath showing instruction fetch through the PC, ROM and decoder, and execution through the register file, ALU, stack, RAM and writeback selection.](docs/architecture-overview.png)

| Area | Design |
| --- | --- |
| Datapath | 16-bit ALU and registers, with 31 writable registers and constant-zero R0 |
| Instruction encoding | Fixed 24-bit words with a 6-bit opcode and opcode-specific operand fields |
| Memory | Separate 1,024-word instruction ROM and 1,024-word data RAM |
| Execution | Arithmetic and logic, memory operations, conditional branches, calls and returns, and a stack backed by data RAM |

This project defines its own ISA. The 37 explicit decoder cases describe the RTL decode surface. Functional coverage is limited to the cases and paths identified in the verification chapter.

## Build and use

Run from the repository root in Bash. Python 3 and its standard library are sufficient for assembly. The assembler uses fixed filenames, so this example runs in a temporary directory and preserves the tracked ROM image.

~~~sh
repo="$PWD"
work=$(mktemp -d)
cp docs/data/examples.asm "$work/main.asm"
(
  cd "$work"
  python3 "$repo/Assembler.py"
)
~~~

The example produces the normalized assembly and a ROM image. For a fresh simulation, install Icarus Verilog and use the following commands in the same shell. These commands come from the manual and were not rerun for this README.

~~~sh
(
  cd "$work"
  iverilog -g2012 -I "$repo/src" -s cpu_tb -o cpu.vvp \
    "$repo/src/cpu_top.v" "$repo/src/cpu_tb.v"
  timeout 5s vvp cpu.vvp
)
~~~

Use GTKWave to open the resulting waveform or the [archived VCD](src/cpu_waves.vcd). Run the existing evidence checker with `python3 docs/data/check_evidence.py`. Rebuild the manual with `make -C docs pdf` using the [TeX prerequisites](docs/README.md#build).

| Location | Contents |
| --- | --- |
| [src/](src/) | Verilog implementation, CPU testbench, archived ROM and waveform |
| [tb/](tb/) | Alternate CPU and legacy unit testbenches |
| [Assembler.py](Assembler.py), [main.asm](main.asm), [main_norm.asm](main_norm.asm) | Assembler, original program and archived normalized input |
| [docs/](docs/) | Technical reference, [assembly example](docs/data/examples.asm) and [evidence checker](docs/data/check_evidence.py) |

## Verification and limitations

During documentation verification, the stock assembler reproduced all 149 archived ROM records from `main_norm.asm`. Fifteen example encodings matched independent expectations. The archived VCD was checked across 149 post-reset rising clock observations, including call, return and halt behavior. Andreas reports successful simulation during original development. Fresh RTL simulation, synthesis and timing closure remain unverified. The processor has never been tested on physical FPGA hardware.

The ALU has a right-shift mode, but the processor's shift case selects the zero register and the assembler emits neither shift mnemonic. The assembler can also emit over-width words, and some legacy benches use outdated ports. The [limitations chapter](docs/chapters/13-limitations.tex) explains the known gaps and outlines the checks needed for a fresh simulation baseline.

## Authorship and licensing

Andreas Fanninger independently designed the processor architecture and wrote the Verilog RTL. The Python assembler was developed with AI assistance.

The repository has no project-wide license file. The documentation fonts carry their own [SIL Open Font License](docs/framework/fonts/LICENSE.txt).

## Related projects

- [FeeRTOS](https://github.com/DasMammut/FeeRTOS) — Embedded real-time operating system kernel for AVR microcontrollers.
- [FeeFS](https://github.com/DasMammut/FeeFS) — Relocatable byte-array filesystem architecture implemented in C.
