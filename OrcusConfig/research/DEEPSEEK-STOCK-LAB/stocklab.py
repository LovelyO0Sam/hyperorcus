"""Static, offline reverse-engineering helpers for the ORCUS 0.0.1.9 CPURAD images.

This module deliberately has no device, flashing, patching, or network code.  It
only reads the two ordinary-readable ASCII Intel HEX inputs and the immutable
STOCK-FUNCTION-MAP-MASTER-V5 catalogue.  All derived files are written below
the lab directory.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import json
import struct
from typing import Iterable

from capstone import (
    CS_ARCH_ARM,
    CS_MODE_LITTLE_ENDIAN,
    CS_MODE_MCLASS,
    CS_MODE_THUMB,
    Cs,
)
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG, ARM_REG_PC


HERE = Path(__file__).resolve().parent
ORCUS_ROOT = HERE.parents[1]
MASTER_DIR = HERE.parent / "STOCK-FUNCTION-MAP-MASTER-V5"
FW_ROOT = ORCUS_ROOT / "bin" / "source" / "firmware" / "ORCUS"

IMAGE_FACTS = {
    "mouse_cpurad": {
        "path": FW_ROOT / "mouse" / "DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
        "hex_bytes": 494603,
        "base": 0x0E067000,
        "end": 0x0E091EA4,
        "defined": 175770,
        "copies": (
            (0x0E08A570, 0x23001C58, 0x4D88),
            (0x0E08F2F8, 0x230069E0, 0x2B98),
        ),
    },
    "receiver_cpurad": {
        "path": FW_ROOT / "receiver" / "DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex",
        "sha256": "3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3",
        "hex_bytes": 263337,
        "base": 0x0E0B1000,
        "end": 0x0E0C7D84,
        "defined": 93564,
        "copies": (
            (0x0E0C3ABC, 0x230017A0, 0x2240),
            (0x0E0C5CFC, 0x230039E0, 0x2080),
        ),
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SparseHex:
    """Minimal strict Intel HEX reader with defined-byte tracking."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.mem: dict[int, int] = {}
        upper = 0
        eof = False
        self.record_count = 0
        self.entry = None
        for lineno, line in enumerate(self.path.read_text("ascii").splitlines(), 1):
            if eof:
                raise ValueError(f"{self.path.name}:{lineno}: record after EOF")
            if not line.startswith(":"):
                raise ValueError(f"{self.path.name}:{lineno}: not Intel HEX")
            raw = bytes.fromhex(line[1:])
            n, lo, typ = raw[0], int.from_bytes(raw[1:3], "big"), raw[3]
            if len(raw) != n + 5 or sum(raw) & 0xFF:
                raise ValueError(f"{self.path.name}:{lineno}: bad record length/checksum")
            self.record_count += 1
            data = raw[4:-1]
            if typ == 0:
                if lo + n > 0x10000:
                    raise ValueError(f"{self.path.name}:{lineno}: record crosses 64K")
                for i, byte in enumerate(data):
                    address = upper + lo + i
                    if address in self.mem:
                        raise ValueError(f"{self.path.name}:{lineno}: overlapping data")
                    self.mem[address] = byte
            elif typ == 1:
                if n != 0 or lo != 0:
                    raise ValueError(f"{self.path.name}:{lineno}: malformed EOF")
                eof = True
            elif typ in (2, 4):
                if n != 2 or lo != 0:
                    raise ValueError(f"{self.path.name}:{lineno}: malformed page record")
                upper = int.from_bytes(data, "big") << (4 if typ == 2 else 16)
            elif typ == 5:
                if n != 4 or lo != 0:
                    raise ValueError(f"{self.path.name}:{lineno}: malformed entry record")
                self.entry = int.from_bytes(data, "big")
            else:
                raise ValueError(f"{self.path.name}:{lineno}: unsupported record type {typ}")
        if not eof or not self.mem:
            raise ValueError(f"{self.path.name}: missing EOF or data")
        self.base = min(self.mem)
        self.end = max(self.mem) + 1
        # Dense copy makes repeated CFG reads cheap.  Undefined holes remain
        # explicitly tracked and are never silently treated as image data.
        self.bytes = bytearray([0xFF]) * (self.end - self.base)
        self.defined = bytearray(self.end - self.base)
        for address, byte in self.mem.items():
            offset = address - self.base
            self.bytes[offset] = byte
            self.defined[offset] = 1

    def is_defined(self, address: int, size: int) -> bool:
        if address < self.base or address + size > self.end:
            return False
        return all(self.defined[address - self.base : address - self.base + size])

    def read(self, address: int, size: int) -> bytes:
        if not self.is_defined(address, size):
            raise ValueError(f"undefined image bytes at {address:#x}+{size}")
        offset = address - self.base
        return bytes(self.bytes[offset : offset + size])

    def u32(self, address: int) -> int:
        return struct.unpack("<I", self.read(address, 4))[0]


class ImageView:
    """The flash image plus documented boot copies into SRAM."""

    def __init__(self, role: str):
        self.role = role
        self.facts = IMAGE_FACTS[role]
        path = self.facts["path"]
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.stat().st_size != self.facts["hex_bytes"]:
            raise ValueError(f"{role}: unexpected HEX file size")
        if sha256(path) != self.facts["sha256"]:
            raise ValueError(f"{role}: STOCK SHA256 mismatch")
        self.hex = SparseHex(path)
        if (self.hex.base, self.hex.end) != (self.facts["base"], self.facts["end"]):
            raise ValueError(f"{role}: unexpected address range")
        if len(self.hex.mem) != self.facts["defined"]:
            raise ValueError(f"{role}: unexpected defined-byte count")
        self.copies = tuple(self.facts["copies"])
        for source, destination, size in self.copies:
            if not self.hex.is_defined(source, size):
                raise ValueError(f"{role}: undefined boot-copy source")
        # Only original flash and the explicitly documented copy destinations
        # are readable.  Other SRAM is runtime state, not static firmware.
        self.intervals = [(self.hex.base, self.hex.end)]
        self.intervals += [(dest, dest + size) for _, dest, size in self.copies]
        self.intervals.sort()

    def is_mapped(self, address: int, size: int = 1) -> bool:
        return any(a <= address and address + size <= b for a, b in self.intervals)

    def resolve(self, address: int) -> tuple[int, str]:
        """Map a virtual/copy address to its original flash byte address."""
        for source, destination, size in self.copies:
            if destination <= address < destination + size:
                return source + address - destination, "boot_copy"
        if self.hex.base <= address < self.hex.end:
            return address, "flash"
        raise ValueError(f"{address:#x} is not backed by defined image bytes")

    def original_address(self, address: int) -> int:
        return self.resolve(address)[0]

    def read(self, address: int, size: int) -> bytes:
        original, _ = self.resolve(address)
        return self.hex.read(original, size)

    def u32(self, address: int) -> int:
        return struct.unpack("<I", self.read(address, 4))[0]

    def is_zero_or_ff(self, address: int, size: int) -> bool:
        if not self.is_mapped(address, size):
            return False
        payload = self.read(address, size)
        return all(b in (0x00, 0xFF) for b in payload)


def load_master() -> dict:
    path = MASTER_DIR / "master.json"
    return json.loads(path.read_text("utf-8"))


def load_entries() -> list[dict]:
    return load_master()["catalogue"]


def entry_label(entry: dict) -> str:
    records = entry.get("source_records", [])
    if not records:
        return "ordinary_entry"
    newest = records[-1]
    return str(newest.get("alias") or newest.get("label") or "ordinary_entry")


def entry_aliases(entry: dict) -> list[str]:
    aliases = []
    for record in entry.get("source_records", []):
        name = record.get("alias") or record.get("label")
        if name and name not in aliases:
            aliases.append(str(name))
    return aliases


def _halfword_is_32bit(halfword: int) -> bool:
    return ((halfword >> 11) & 0x1F) in (0x1D, 0x1E, 0x1F)


@dataclass
class RecoveredFunction:
    role: str
    start: int
    limit: int
    label: str
    instructions: dict[int, object] = field(default_factory=dict)
    calls: list[tuple[int, int]] = field(default_factory=list)
    indirect_calls: list[tuple[int, str]] = field(default_factory=list)
    branch_targets: set[int] = field(default_factory=set)
    external_conditional_exits: list[tuple[int, int]] = field(default_factory=list)
    tail_targets: list[tuple[int, int]] = field(default_factory=list)
    indirect_tails: list[tuple[int, str]] = field(default_factory=list)
    returns: list[int] = field(default_factory=list)
    literals: dict[int, int] = field(default_factory=dict)
    external_literals: dict[int, int] = field(default_factory=dict)
    tables: list[dict] = field(default_factory=list)
    unresolved: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    worklist_spins: int = 0
    stop_starts: set[int] = field(default_factory=set)
    extended_region: bool = False

    @property
    def code_end(self) -> int:
        if not self.instructions:
            return self.start
        return max(address + instruction.size for address, instruction in self.instructions.items())

    @property
    def footprint_end(self) -> int:
        ends = [self.code_end]
        ends += [address + 4 for address in self.literals]
        ends += [table["end"] for table in self.tables]
        return max(ends)

    @property
    def span_bytes(self) -> int:
        return self.footprint_end - self.start

    @property
    def complete(self) -> bool:
        return bool(self.instructions) and not self.unresolved and self.footprint_end <= self.limit

    def to_json(self) -> dict:
        ordered = sorted(self.instructions)
        return {
            "start": hex(self.start),
            "limit": hex(self.limit),
            "label": self.label,
            "instruction_count": len(self.instructions),
            "code_end": hex(self.code_end),
            "footprint_end": hex(self.footprint_end),
            "span_bytes": self.span_bytes,
            "control_flow_complete": self.complete,
            "returns": [hex(x) for x in sorted(set(self.returns))],
            "calls": [
                {"site": hex(site), "target": hex(target)}
                for site, target in sorted(set(self.calls))
            ],
            "indirect_calls": [
                {"site": hex(site), "register": reg}
                for site, reg in sorted(set(self.indirect_calls))
            ],
            "tail_targets": [
                {"site": hex(site), "target": hex(target)}
                for site, target in sorted(set(self.tail_targets))
            ],
            "indirect_tails": [
                {"site": hex(site), "register": reg}
                for site, reg in sorted(set(self.indirect_tails))
            ],
            "external_conditional_exits": [
                {"site": hex(site), "target": hex(target)}
                for site, target in sorted(set(self.external_conditional_exits))
            ],
            "literals": [
                {"address": hex(address), "value": hex(value)}
                for address, value in sorted(self.literals.items())
            ],
            "external_literals": [
                {"address": hex(address), "value": hex(value)}
                for address, value in sorted(self.external_literals.items())
            ],
            "jump_tables": self.tables,
            "unresolved": self.unresolved,
            "notes": self.notes,
            "stop_at_catalogued_entries": bool(self.stop_starts),
            "extended_region_search": self.extended_region,
            "addresses": [hex(address) for address in ordered],
            "instruction_bytes": sum(instruction.size for instruction in self.instructions.values()),
        }


class Disassembler:
    def __init__(self):
        # MCLASS is required for ordinary Armv8-M instructions such as
        # MRS basepri/Primask; without it Capstone silently stops at them.
        self.md = Cs(
            CS_ARCH_ARM,
            CS_MODE_THUMB | CS_MODE_MCLASS | CS_MODE_LITTLE_ENDIAN,
        )
        self.md.detail = True

    def one(self, view: ImageView, address: int):
        halfword = struct.unpack("<H", view.read(address, 2))[0]
        size = 4 if _halfword_is_32bit(halfword) else 2
        code = view.read(address, size)
        instructions = list(self.md.disasm(code, address, count=1))
        if len(instructions) != 1:
            raise ValueError(f"Capstone failed at {address:#x}: {code.hex()}")
        instruction = instructions[0]
        if instruction.address != address or instruction.size != size:
            raise ValueError(f"Capstone size mismatch at {address:#x}")
        return instruction

    @staticmethod
    def pc_literal_address(address: int, displacement: int) -> int:
        # Thumb PC reads as Align(instruction_address + 4, 4).
        return ((address + 4) & ~3) + displacement

    def recover(
        self,
        view: ImageView,
        start: int,
        limit: int,
        label: str,
        stop_starts: set[int] | None = None,
        extended_region: bool = False,
    ) -> RecoveredFunction:
        function = RecoveredFunction(view.role, start, limit, label)
        function.stop_starts = set(stop_starts or ())
        function.extended_region = extended_region
        pending = [start]
        queued = {start}
        while pending:
            address = pending.pop()
            if address in function.instructions:
                continue
            if address >= limit or address < start:
                function.unresolved.append(
                    f"internal worklist escaped interval: {address:#x}"
                )
                continue
            if not view.is_mapped(address, 2):
                function.unresolved.append(f"unmapped instruction address {address:#x}")
                continue
            try:
                instruction = self.one(view, address)
            except Exception as exc:  # decode failure is evidence, never ignored
                function.unresolved.append(
                    f"cannot decode at {address:#x}: {type(exc).__name__}: {exc}"
                )
                continue
            function.instructions[address] = instruction
            old_len = len(function.unresolved)
            self._analyse(
                view,
                function,
                instruction,
                pending,
                queued,
            )
            if function.worklist_spins > 20000:
                function.unresolved.append("worklist safety limit exceeded")
                break
            if len(function.unresolved) != old_len and len(function.unresolved) > 200:
                function.unresolved.append("too many unresolved events; stopped")
                break
        if function.footprint_end > limit:
            function.unresolved.append(
                f"footprint {function.footprint_end:#x} crosses next-entry limit {limit:#x}"
            )
        # A complete reachable body should not contain an instruction at or
        # beyond a catalogued next entry.  This is already guaranteed by limit.
        return function

    def _enqueue(
        self,
        function: RecoveredFunction,
        pending: list[int],
        queued: set[int],
        target: int,
    ) -> None:
        target &= ~1
        function.branch_targets.add(target)
        if target in queued:
            return
        if function.start <= target < function.limit:
            queued.add(target)
            pending.append(target)
            function.worklist_spins += 1
        else:
            function.unresolved.append(
                f"internal branch target outside interval: {target:#x}"
            )

    def _analyse(
        self,
        view: ImageView,
        function: RecoveredFunction,
        instruction,
        pending: list[int],
        queued: set[int],
    ) -> None:
        address = instruction.address
        mnemonic = instruction.mnemonic.lower()
        fallthrough = address + instruction.size
        operands = instruction.operands

        # Calls return to their fallthrough; their targets are not part of the
        # current function.  A register-indirect BLX is still a call.
        if mnemonic in ("bl", "blx") or "call" in [
            instruction.group_name(group) for group in instruction.groups
        ]:
            if operands and operands[0].type == ARM_OP_IMM:
                target = operands[0].imm & ~1
                function.calls.append((address, target))
            elif operands and operands[0].type == ARM_OP_REG:
                function.indirect_calls.append(
                    (address, instruction.reg_name(operands[0].reg))
                )
            else:
                function.unresolved.append(
                    f"unclassified call at {address:#x}: {instruction.op_str}"
                )
            if fallthrough < function.limit:
                self._enqueue(function, pending, queued, fallthrough)
            else:
                function.unresolved.append(
                    f"call fallthrough beyond interval at {address:#x}"
                )
            return

        # Return patterns used by this ARMv8-M Thumb compiler.
        if mnemonic == "bx" and operands and operands[0].type == ARM_OP_REG:
            reg = instruction.reg_name(operands[0].reg)
            if reg == "lr":
                function.returns.append(address)
            else:
                function.indirect_tails.append((address, reg))
            return
        if mnemonic in ("pop", "pop.w", "ldm", "ldm.w", "ldmfd", "ldmfd.w"):
            if "pc" in instruction.op_str:
                function.returns.append(address)
            else:
                if fallthrough < function.limit:
                    self._enqueue(function, pending, queued, fallthrough)
                else:
                    function.unresolved.append(
                        f"pop/ldm fallthrough beyond interval at {address:#x}"
                    )
            return
        if mnemonic in ("ldr", "ldr.w") and operands:
            if len(operands) >= 2 and operands[0].type == ARM_OP_REG:
                destination = instruction.reg_name(operands[0].reg)
                if destination == "pc":
                    if operands[1].type == ARM_OP_MEM:
                        mem = operands[1].mem
                        if mem.index != 0 and "lsl #2" in instruction.op_str:
                            self._analyse_pointer_table(
                                view,
                                function,
                                instruction,
                                pending,
                                queued,
                            )
                        elif mem.base == ARM_REG_PC and mem.index == 0:
                            literal = (
                                self.pc_literal_address(address, mem.disp) & ~3
                            )
                            try:
                                target = view.u32(literal) & ~1
                            except ValueError:
                                target = None
                            if function.start <= literal and literal + 4 <= function.limit:
                                function.literals[literal] = view.u32(literal)
                            if target is not None:
                                function.tail_targets.append((address, target))
                            else:
                                function.indirect_tails.append(
                                    (address, "pc-literal-load")
                                )
                        elif mem.index == 0:
                            function.indirect_tails.append(
                                (address, "pc-memory-load")
                            )
                        else:
                            function.unresolved.append(
                                f"unmodelled ldr pc at {address:#x}: "
                                f"{instruction.op_str}"
                            )
                    else:
                        function.indirect_tails.append(
                            (address, "pc-register-load")
                        )
                    return
        if mnemonic in ("mov", "mov.w") and operands:
            if len(operands) >= 2 and operands[0].type == ARM_OP_REG:
                if instruction.reg_name(operands[0].reg) == "pc":
                    function.indirect_tails.append((address, "pc-register-mov"))
                    return

        # TBB/TBH jump tables are data adjacent to the instruction.  Recover
        # them only when the immediately preceding cmp/bhi supplies the index
        # bound; otherwise leave the function visibly incomplete.
        if mnemonic in ("tbb", "tbh"):
            self._analyse_table(view, function, instruction, pending, queued)
            return

        branch_group = "jump" in [
            instruction.group_name(group) for group in instruction.groups
        ]
        is_direct_branch = (
            branch_group
            and operands
            and operands[0].type == ARM_OP_IMM
            and mnemonic not in ("bl", "blx")
        )
        if is_direct_branch:
            target = operands[0].imm & ~1
            unconditional = mnemonic in ("b", "b.w")
            if unconditional and self._is_epilogue_tail_branch(
                view, function, address
            ):
                function.tail_targets.append((address, target))
                return
            if target in function.stop_starts and target != function.start:
                if unconditional:
                    function.tail_targets.append((address, target))
                else:
                    function.external_conditional_exits.append((address, target))
                    if fallthrough < function.limit:
                        self._enqueue(function, pending, queued, fallthrough)
                    else:
                        function.unresolved.append(
                            f"conditional fallthrough beyond interval at {address:#x}"
                        )
                return
            if function.start <= target < function.limit:
                function.branch_targets.add(target)
                if target not in queued:
                    queued.add(target)
                    pending.append(target)
                    function.worklist_spins += 1
                if not unconditional:
                    if fallthrough < function.limit:
                        self._enqueue(function, pending, queued, fallthrough)
                    else:
                        function.unresolved.append(
                            f"conditional fallthrough beyond interval at {address:#x}"
                        )
                return
            # A direct exit/tail call.  Conditional exits still have the
            # fallthrough path; unconditional exits terminate this path.
            if unconditional:
                function.tail_targets.append((address, target))
                return
            function.external_conditional_exits.append((address, target))
            if fallthrough < function.limit:
                self._enqueue(function, pending, queued, fallthrough)
            else:
                function.unresolved.append(
                    f"conditional fallthrough beyond interval at {address:#x}"
                )
            return

        # CBZ/CBNZ do not always carry the 'jump' group, so handle directly.
        if mnemonic in ("cbz", "cbnz"):
            if len(operands) >= 2 and operands[1].type == ARM_OP_IMM:
                target = operands[1].imm & ~1
                if target in function.stop_starts and target != function.start:
                    function.external_conditional_exits.append((address, target))
                elif function.start <= target < function.limit:
                    function.branch_targets.add(target)
                    if target not in queued:
                        queued.add(target)
                        pending.append(target)
                        function.worklist_spins += 1
                else:
                    function.external_conditional_exits.append((address, target))
                if fallthrough < function.limit:
                    self._enqueue(function, pending, queued, fallthrough)
                else:
                    function.unresolved.append(
                        f"cbz fallthrough beyond interval at {address:#x}"
                    )
            else:
                function.unresolved.append(f"malformed cbz at {address:#x}")
            return

        # Any remaining instruction with an indirect control-transfer mnemonic
        # that we do not model must stay unresolved rather than being treated
        # as ordinary arithmetic.
        if branch_group:
            function.unresolved.append(
                f"unmodelled control transfer at {address:#x}: "
                f"{mnemonic} {instruction.op_str}"
            )
            return

        # Track PC-relative literal loads, including the final return veneer
        # cases handled above (we still want the literal value visible).
        for operand in operands:
            if operand.type != ARM_OP_MEM:
                continue
            if operand.mem.base != ARM_REG_PC:
                continue
            literal_address = self.pc_literal_address(address, operand.mem.disp)
            literal_address &= ~3
            try:
                value = view.u32(literal_address)
            except ValueError:
                value = None
            if function.start <= literal_address and literal_address + 4 <= function.limit:
                if literal_address not in function.literals:
                    function.literals[literal_address] = value
            else:
                if literal_address not in function.external_literals:
                    function.external_literals[literal_address] = value

        # Normal fallthrough (including IT instructions and conditional
        # instructions other than the branches already handled).
        if fallthrough < function.limit:
            self._enqueue(function, pending, queued, fallthrough)
        elif fallthrough == function.limit:
            # Falling into the next catalogued entry is not a local terminator.
            function.unresolved.append(
                f"sequential fallthrough reaches next entry at {fallthrough:#x}"
            )
        else:
            function.unresolved.append(
                f"sequential fallthrough beyond interval at {address:#x}"
            )

    def _previous_candidates(
        self,
        view: ImageView,
        function: RecoveredFunction,
        end_address: int,
    ):
        """Yield plausible immediately-preceding instructions ending at end_address."""
        seen = set()
        for size in (2, 4):
            candidate = end_address - size
            if candidate < function.start or candidate in seen:
                continue
            seen.add(candidate)
            try:
                instruction = self.one(view, candidate)
            except ValueError:
                continue
            if instruction.address + instruction.size == end_address:
                yield instruction

    def _predecessor_chains(
        self,
        view: ImageView,
        function: RecoveredFunction,
        end_address: int,
        max_depth: int = 8,
    ):
        """Return plausible decoded chains immediately preceding end_address."""
        results = []
        seen_results = set()

        def walk(current, reverse_chain):
            candidates = list(
                self._previous_candidates(view, function, current)
            )
            if len(reverse_chain) >= max_depth or not candidates:
                key = tuple((i.address, i.size) for i in reversed(reverse_chain))
                if key not in seen_results:
                    seen_results.add(key)
                    results.append(list(reversed(reverse_chain)))
                return
            for candidate in candidates:
                walk(candidate.address, reverse_chain + [candidate])

        walk(end_address, [])
        return [chain for chain in results if chain]

    @staticmethod
    def _bound_from_chain(chain, index_reg: str):
        """Find cmp rN,#max and its guarding bhi in one predecessor chain."""
        last_bhi = None
        for index, instruction in enumerate(chain):
            if instruction.mnemonic.lower() in ("bhi", "bhi.w"):
                last_bhi = index
        if last_bhi is None:
            return None
        for instruction in reversed(chain[:last_bhi]):
            if instruction.mnemonic.lower() not in ("cmp", "cmp.w"):
                continue
            operands = instruction.operands
            if (
                len(operands) >= 2
                and operands[0].type == ARM_OP_REG
                and instruction.reg_name(operands[0].reg) == index_reg
                and operands[1].type == ARM_OP_IMM
            ):
                return operands[1].imm
        return None

    def _is_epilogue_tail_branch(
        self,
        view: ImageView,
        function: RecoveredFunction,
        address: int,
    ) -> bool:
        """Detect pop/ldm {..., lr} immediately followed by unconditional b."""
        for previous in self._previous_candidates(view, function, address):
            mnemonic = previous.mnemonic.lower()
            if mnemonic in (
                "pop",
                "pop.w",
                "ldm",
                "ldm.w",
                "ldmfd",
                "ldmfd.w",
            ):
                if "lr" in previous.op_str and "pc" not in previous.op_str:
                    return True
        return False

    def _table_base_from_chain(
        self,
        view: ImageView,
        chain,
        base_register: str,
    ):
        """Resolve the table base written immediately before an indirect jump."""
        for instruction in reversed(chain):
            operands = instruction.operands
            if not operands or operands[0].type != ARM_OP_REG:
                continue
            if instruction.reg_name(operands[0].reg) != base_register:
                continue
            mnemonic = instruction.mnemonic.lower()
            if mnemonic in ("adr", "adr.w") and len(operands) >= 2:
                if operands[1].type != ARM_OP_IMM:
                    return None
                return ((instruction.address + 4) & ~3) + operands[1].imm
            if mnemonic in ("add", "add.w") and len(operands) >= 3:
                if (
                    operands[1].type == ARM_OP_REG
                    and instruction.reg_name(operands[1].reg) == "pc"
                    and operands[2].type == ARM_OP_IMM
                ):
                    return ((instruction.address + 4) & ~3) + operands[2].imm
            if mnemonic in ("ldr", "ldr.w") and len(operands) >= 2:
                if operands[1].type != ARM_OP_MEM:
                    return None
                mem = operands[1].mem
                if mem.base == ARM_REG_PC and mem.index == 0:
                    literal = (
                        self.pc_literal_address(instruction.address, mem.disp)
                        & ~3
                    )
                    try:
                        return view.u32(literal)
                    except ValueError:
                        return None
                return None
            if mnemonic in ("mov", "mov.w") and len(operands) >= 2:
                if operands[1].type == ARM_OP_IMM:
                    return operands[1].imm
                return None
        return None

    def _table_bound(
        self,
        view: ImageView,
        function: RecoveredFunction,
        address: int,
        index_reg: str,
    ):
        # Compiler switch idiom:
        #   cmp  rN, #count-1
        #   bhi  default       ; may be 2 or 4 bytes
        #   tbb  [pc, rN]      ; or tbh [pc, rN, lsl #1]
        previous_branches = [
            instruction
            for instruction in self._previous_candidates(view, function, address)
            if instruction.mnemonic.lower() in ("bhi", "bhi.w")
        ]
        for branch in previous_branches:
            for compare in self._previous_candidates(
                view, function, branch.address
            ):
                if compare.mnemonic.lower() not in ("cmp", "cmp.w"):
                    continue
                operands = compare.operands
                if (
                    len(operands) >= 2
                    and operands[0].type == ARM_OP_REG
                    and compare.reg_name(operands[0].reg) == index_reg
                    and operands[1].type == ARM_OP_IMM
                ):
                    return operands[1].imm
        # More general idiom: cmp / bhi / setup / tbb or tbh.
        chains = self._predecessor_chains(view, function, address)
        found = [
            bound
            for chain in chains
            if (bound := self._bound_from_chain(chain, index_reg)) is not None
        ]
        return max(set(found)) if found else None

    def _analyse_table(
        self,
        view: ImageView,
        function: RecoveredFunction,
        instruction,
        pending: list[int],
        queued: set[int],
    ) -> None:
        address = instruction.address
        mnemonic = instruction.mnemonic.lower()
        operands = instruction.operands
        if not operands or operands[0].type != ARM_OP_MEM:
            function.unresolved.append(f"malformed {mnemonic} at {address:#x}")
            return
        mem = operands[0].mem
        index_reg_id = mem.index
        try:
            index_reg = instruction.reg_name(index_reg_id)
        except Exception:
            function.unresolved.append(f"unknown table index at {address:#x}")
            return

        bound = self._table_bound(view, function, address, index_reg)
        if bound is None or bound < 0 or bound > 255:
            function.unresolved.append(
                f"{mnemonic} at {address:#x}: no recoverable cmp bound for {index_reg}"
            )
            return
        count = bound + 1
        # The table starts immediately after the 4-byte TBB/TBH instruction.
        # Unlike the architectural literal-load PC, this base is not forced to
        # a 4-byte boundary (observed at 0x0e06a156 in the stock mouse image).
        table_base = address + instruction.size
        width = 1 if mnemonic == "tbb" else 2
        table_size = count * width
        if table_base < function.start or table_base + table_size > function.limit:
            function.unresolved.append(
                f"{mnemonic} at {address:#x}: table crosses interval"
            )
            return
        try:
            raw = view.read(table_base, table_size)
        except ValueError as exc:
            function.unresolved.append(
                f"{mnemonic} at {address:#x}: table bytes unavailable: {exc}"
            )
            return
        entries = []
        for index in range(count):
            if width == 1:
                value = raw[index]
            else:
                value = struct.unpack_from("<H", raw, index * 2)[0]
            case_target = table_base + 2 * value
            entries.append(
                {
                    "index": index,
                    "halfword_offset": value,
                    "target": hex(case_target),
                }
            )
            if case_target in function.stop_starts and case_target != function.start:
                function.tail_targets.append((address, case_target))
            else:
                self._enqueue(function, pending, queued, case_target)
        function.tables.append(
            {
                "instruction": hex(address),
                "mnemonic": mnemonic,
                "index_register": index_reg,
                "bound": bound,
                "table_begin": hex(table_base),
                "table_end": hex(table_base + table_size),
                "end": table_base + table_size,
                "cases": entries,
            }
        )

    def _analyse_pointer_table(
        self,
        view: ImageView,
        function: RecoveredFunction,
        instruction,
        pending: list[int],
        queued: set[int],
    ) -> None:
        """Recover ldr.w pc, [base, index, lsl #2] pointer jump tables."""
        address = instruction.address
        operands = instruction.operands
        if len(operands) < 2 or operands[1].type != ARM_OP_MEM:
            function.unresolved.append(
                f"malformed pointer switch at {address:#x}"
            )
            return
        mem = operands[1].mem
        base_reg = instruction.reg_name(mem.base)
        index_reg = instruction.reg_name(mem.index)
        if "lsl #2" not in instruction.op_str:
            function.unresolved.append(
                f"unsupported pointer-switch scale at {address:#x}: "
                f"{instruction.op_str}"
            )
            return
        chains = self._predecessor_chains(view, function, address)
        chains.sort(key=len, reverse=True)
        base = None
        bound = None
        for chain in chains:
            candidate_base = self._table_base_from_chain(
                view, chain, base_reg
            )
            candidate_bound = self._bound_from_chain(chain, index_reg)
            if candidate_base is not None and candidate_bound is not None:
                base, bound = candidate_base, candidate_bound
                break
        if base is None or bound is None or bound < 0 or bound > 255:
            function.unresolved.append(
                f"ldr-pc switch at {address:#x}: base={base} bound={bound}"
            )
            return
        count = bound + 1
        table_begin = base
        table_size = count * 4
        table_end = table_begin + table_size
        if table_begin < function.start or table_end > function.limit:
            function.unresolved.append(
                f"ldr-pc switch at {address:#x}: table outside interval"
            )
            return
        try:
            raw = view.read(table_begin, table_size)
        except ValueError as exc:
            function.unresolved.append(
                f"ldr-pc switch at {address:#x}: table unavailable: {exc}"
            )
            return
        entries = []
        for index in range(count):
            value = struct.unpack_from("<I", raw, index * 4)[0]
            case_target = value & ~1
            entries.append(
                {
                    "index": index,
                    "target": hex(case_target),
                    "raw_value": hex(value),
                }
            )
            if case_target in function.stop_starts and case_target != function.start:
                function.tail_targets.append((address, case_target))
            else:
                self._enqueue(function, pending, queued, case_target)
        function.tables.append(
            {
                "instruction": hex(address),
                "mnemonic": "ldr pc pointer table",
                "index_register": index_reg,
                "bound": bound,
                "table_begin": hex(table_begin),
                "table_end": hex(table_end),
                "end": table_end,
                "cases": entries,
            }
        )


def entries_by_role(entries: Iterable[dict]) -> dict[str, list[dict]]:
    out = {"mouse_cpurad": [], "receiver_cpurad": []}
    for entry in entries:
        out.setdefault(entry["image_role"], []).append(entry)
    for role in out:
        out[role].sort(key=lambda entry: int(entry["entry_address"], 16))
    return out


def build_views() -> dict[str, ImageView]:
    return {role: ImageView(role) for role in IMAGE_FACTS}


def recover_all() -> dict:
    disassembler = Disassembler()
    views = build_views()
    entries = load_entries()
    by_role = entries_by_role(entries)
    functions = []
    for role in ("mouse_cpurad", "receiver_cpurad"):
        view = views[role]
        rows = by_role[role]
        role_entries = {
            int(entry["entry_address"], 16) & ~1 for entry in rows
        }
        for index, entry in enumerate(rows):
            start = int(entry["entry_address"], 16) & ~1
            if not view.is_mapped(start, 2):
                functions.append(
                    {
                        "image_role": role,
                        "start": hex(start),
                        "limit": None,
                        "label": entry_label(entry),
                        "control_flow_complete": False,
                        "static_bytes_available": False,
                        "unresolved": [
                            "no defined static bytes in the readable HEX or documented boot copies"
                        ],
                    }
                )
                continue
            # Usually the next independently catalogued entry is also the next
            # function start.  A few entries (receiver worker 0x230019bc) jump
            # over an embedded independent local entry; those are handled by
            # the explicit overlap audit and extension pass, not by silently
            # treating tail calls as part of every caller.
            if index + 1 < len(rows):
                limit = int(rows[index + 1]["entry_address"], 16) & ~1
            else:
                candidates = [
                    end for begin, end in view.intervals if begin <= start < end
                ]
                limit = min(candidates)
            if limit <= start:
                raise AssertionError(f"bad limit for {start:#x}")
            function = disassembler.recover(
                view, start, limit, entry_label(entry)
            )
            if not function.complete:
                # Some independent local entries sit inside a larger ordinary
                # function and are reached by fallthrough or a jump over the
                # embedded entry.  Retry over the full readable interval, but
                # stop at direct branches into other catalogued entries so a
                # tail call cannot absorb the callee's body.
                candidates = [
                    end for begin, end in view.intervals if begin <= start < end
                ]
                region_limit = min(candidates)
                extended = disassembler.recover(
                    view,
                    start,
                    region_limit,
                    entry_label(entry),
                    stop_starts=role_entries,
                    extended_region=True,
                )
                if extended.complete or len(extended.unresolved) < len(
                    function.unresolved
                ):
                    function = extended
            row = function.to_json()
            row["image_role"] = role
            row["catalogue_scope_type"] = entry["scope_type"]
            row["catalogue_complete_function"] = entry["complete_function"]
            row["catalogue_subystem"] = entry["canonical_subsystem"]
            row["catalogue_entry_index"] = index
            row["aliases"] = entry_aliases(entry)
            row["static_bytes_available"] = True
            row["source_address"] = hex(view.original_address(start))
            row["mapping_kind"] = view.resolve(start)[1]
            functions.append(row)
    return {
        "schema": 1,
        "mode": "offline static analysis only; no device I/O; no firmware write",
        "master_v5": {
            "directory": MASTER_DIR.as_posix(),
            "master_sha256": sha256(MASTER_DIR / "master.json"),
            "entry_count": len(entries),
        },
        "images": {
            role: {
                "path": view.facts["path"].as_posix(),
                "sha256": view.facts["sha256"],
                "hex_file_bytes": view.facts["hex_bytes"],
                "defined_record_bytes": view.facts["defined"],
                "base": hex(view.facts["base"]),
                "end": hex(view.facts["end"]),
                "copies": [
                    {
                        "source": hex(source),
                        "destination": hex(destination),
                        "bytes": size,
                    }
                    for source, destination, size in view.copies
                ],
            }
            for role, view in views.items()
        },
        "functions": functions,
    }


if __name__ == "__main__":
    result = recover_all()
    print(json.dumps(result, indent=2, ensure_ascii=False))
