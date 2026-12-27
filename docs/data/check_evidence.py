"""Reproduce the manual's assembler and archived-waveform checks."""
from collections import Counter
from pathlib import Path
import re
import runpy

ROOT = Path(__file__).resolve().parents[2]


def assemble(path):
    script = runpy.run_path(str(ROOT / "Assembler.py"))
    script["lines"][:] = path.read_text().splitlines()
    for stage in ("removeCommentsAndEmptyLines", "handleLabels", "normValue"):
        script[stage]()
    for line in script["lines"]:
        script["assembleLine"](line)
    return script["machine_code"]


def waveform(path):
    """Yield settled snapshots of the checked-in Icarus VCD."""
    scopes, ids, values = [], {}, {}
    timestamp = 0
    for line in path.read_text().splitlines():
        fields = line.split()
        if line.startswith("$scope"):
            scopes.append(fields[2])
        elif line.startswith("$upscope"):
            scopes.pop()
        elif line.startswith("$var"):
            ids[".".join([*scopes, fields[4]])] = fields[3]
        elif line.startswith("#"):
            yield timestamp, values.copy(), ids
            timestamp = int(line[1:])
        elif re.fullmatch(r"b[01xz]+ \S+", line):
            value, identifier = line[1:].split()
            values[identifier] = int(value, 2) if set(value) <= {"0", "1"} else None
        elif re.fullmatch(r"[01xz]\S+", line):
            values[line[1:]] = int(line[0]) if line[0] in "01" else None
    yield timestamp, values.copy(), ids


def check_plot_data(snapshots, names, filename):
    samples = {time: values for time, values, _ in snapshots}
    ids = snapshots[-1][2]
    columns = [ids["cpu_tb.uut." + name] for name in names]
    rows = (ROOT / "docs/data" / filename).read_text().splitlines()[1:]
    for row in rows:
        time, *expected = map(int, row.split())
        assert [samples[time * 1000][id_] for id_ in columns] == expected, row


def check_trace(rom):
    snapshots = list(waveform(ROOT / "src/cpu_waves.vcd"))
    check_plot_data(snapshots, ("CLK", "internal_clk", "PCout", "ram_stack.sp"), "timing-call.dat")
    check_plot_data(
        snapshots, ("CLK", "internal_clk", "CLK_HLT", "system_clk.halted", "PCout"),
        "timing-halt.dat",
    )
    ids = snapshots[-1][2]
    op_counts = Counter()
    control_events = []
    for (_, before, _), (time, after, _) in zip(snapshots, snapshots[1:]):
        def read(name, snapshot=before):
            return snapshot.get(ids["cpu_tb.uut." + name])

        if (read("CLK"), read("CLK", after), read("Reset")) != (0, 1, 0):
            continue
        pc = read("PCout")
        word = read("instruction")
        opcode = read("opcode")
        assert word == int(rom[pc], 2) & 0xFFFFFF, (time, pc, word)
        assert opcode == word >> 18, (time, pc, opcode)
        op_counts[opcode] += 1
        target = (pc + 1) & 0x3FF
        if opcode == 0x23:
            target = (word >> 3) & 0x3FF
            assert read("MemWrite") == 1
            assert read("MemAddr") == read("ram_stack.sp")
            assert read("MemWriteData") == (pc + 1) & 0x3FF
        if opcode == 0x24:
            target = read("MemData") & 0x3FF
            assert read("MemRead") == 1
            assert read("MemAddr") == (read("ram_stack.sp") + 1) & 0x3FF
        assert read("PCout", after) == target, (time, pc, target)
        if opcode in (0x23, 0x24):
            delta = -1 if opcode == 0x23 else 1
            assert read("ram_stack.sp", after) == read("ram_stack.sp") + delta
        if opcode == 0x01:
            assert read("CLK_HLT") == 1 and read("CLK_HLT", after) == 0
            assert read("internal_clk", after) == 0 and read("system_clk.halted", after) == 1
        if opcode in (0x23, 0x24, 0x01):
            control_events.append((time, opcode, pc, target))

    assert sum(op_counts.values()) == 149
    assert len(op_counts) == 13 and op_counts[0x30] == 1
    assert control_events == [
        (85000, 0x23, 6, 16), (765000, 0x24, 83, 7),
        (835000, 0x23, 13, 84), (1485000, 0x24, 148, 14),
        (1505000, 0x01, 15, 16),
    ]
    print("149 archived edges checked for ROM word, opcode and next PC.")
    print("Executed 12 explicit opcodes and reserved opcode 0x30.")
    print("Validated two call writes, two return reads, SP changes and halt state.")


def main():
    decoder = (ROOT / "src/decoder.v").read_text()
    cases = re.findall(r"6'b([01]{6}):", decoder)
    assert [int(bits, 2) for bits in cases] == list(range(37))
    rom = (ROOT / "src/instruction_memory.bin").read_text().splitlines()
    assert assemble(ROOT / "main_norm.asm") == rom
    assert [i for i, word in enumerate(rom) if len(word.replace("_", "")) != 24] == [8, 9, 10]
    try:
        assemble(ROOT / "main.asm")
    except ValueError as error:
        assert "SAVE_REGISTERS:" in str(error)
    else:
        raise AssertionError("Expected the archived source label to fail")
    expected = [
        0x182320, 0x184640, 0x2C2203, 0x0C6080, 0x188080,
        0x108005, 0x18C018, 0x3CC008, 0x700038, 0x8C0058,
        0x040000, 0x84A000, 0x1C48D0, 0x880007, 0x900000,
    ]
    words = assemble(ROOT / "docs/data/examples.asm")
    assert all(len(word.replace("_", "")) == 24 for word in words)
    assert [int(word, 2) for word in words] == expected
    print("37 decoder cases; 149 archived ROM lines reproduced from normalized source.")
    print("Original demo fails at SAVE_REGISTERS:; oversized words at slots 8, 9, 10.")
    print("15 documentation example words match independent encoding expectations.")
    check_trace(rom)


if __name__ == "__main__":
    main()
