# Source evidence map

Baseline `580ba3f2fbf7fad8c34e79a79003af0455ae32bd`. Line numbers refer to that revision. Executable simulation outputs are historical artifacts. The RTL and the Python implementation are authoritative for current source behavior.

| Subject | Source locations | Evidence |
| --- | --- | --- |
| System hierarchy and interface | `src/cpu_top.v:1–73,93–143` | Eight child modules included in the top, three external ports, separate data and instruction paths. |
| Encoding and complete opcode inventory | `src/decoder.v:21–223`, `src/cpu_top.v:20–25,39–42,75–91,104–105,117–124` | 0x00–0x24 explicit, upper six bits select decoder, reserved default increments PC with state enables clear. |
| Register array and aliases | `src/regfile.v:1–30`, `Assembler.py:50–118`, `src/cpu_top.v:75–91` | R0 is hardwired, R1–R31 have no reset, LBI writes R31, aliases R26–R30 do not access dedicated hardware. |
| Datapath and flags | `src/alu.v:14–92`, `src/decoder.v:83–173,181–198` | Carry versus borrow, unsigned comparison, flag storage and branch predicates. SHR requests mode 4 but omits AtoA. |
| PC and halt | `src/pc.v:10–19`, `src/clk_ctrl.v:8–20`, `src/cpu_top.v:30–52` | Asynchronous active-high PC and halt-latch reset, external rising edge latches halt while the same edge can advance PC, 10-bit wrap. |
| Instruction and data memories | `src/instruction_memory.v:1–21`, `src/ram.v:1–22`, `src/cpu_top.v:117–132` | 1,024 words each, asynchronous ROM, conditional latch-like RAM read, synchronous write, no RAM reset. |
| Stack and calls | `src/stack.v:9–36`, `src/decoder.v:199–219`, `src/cpu_top.v:39–42,117–143` | SP base 127, pop address SP+1, 127 valid entries, error not connected, CALL stores next PC, RET target from RAM. |
| Assembler stages and defects | `Assembler.py:3–48,120–169,171–321,323–337` | Semicolon-only comments, regex label replacement, width formatting without validation, no SHR/SHL emission. |
| Demo program | `main.asm:23–48,117–184`, `main_norm.asm:1–149`, `src/instruction_memory.bin:1–149` | Save/restore example, stale normalized source, oversized literals on words 8–10 (zero-based). |
| Verification harnesses and artifacts | `src/cpu_tb.v:1–48`, `tb/cpu_tb.v:1–36`, `tb/tb_alu.v:15–22`, `tb/tb_pc.v:15–22`, `tb/tb_regfile.v:8–24`, `tb/tb_instruction_memory.v:11–14` | Two CPU benches, four stale unit interfaces, archived VVP objects and Icarus VCD. No checked-in model, constraints, FPGA project, synthesis or timing reports. |
| Project context | `README.md`, `PC_FPGA.xlsx` | Project introduction and design workbook. The workbook is design history; for example, its STR operands and stack direction differ from the RTL. Author contribution and physical verification status are author-confirmed. |

Derived verification inputs and commands are described in [the build guide](../README.md). Historical model counts are unverified.
