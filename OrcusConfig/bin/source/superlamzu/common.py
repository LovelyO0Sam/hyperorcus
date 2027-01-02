"""Guarded sparse Intel HEX editing and Thumb assembly for the exact target."""
from pathlib import Path

from . import target as T

from .hexfile import Image


def assemble(source, address):
    import re
    from collections import Counter
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB, KS_MODE_LITTLE_ENDIAN
    if not isinstance(source, str):
        source = "\n".join(source)
    # AUDIT477: probe round 14. A trailing // or @
    # comment after a label operand (adr/cbz/ldr far
    # // x, ldr =value // x) bypasses every
    # $-anchored verification below and wraps/
    # truncates/loads the wrong register silently;
    # dotted labels (a.b far, a.b: prefix, .set a.b)
    # and parenthesized labels (adr r0,(far)) bypass
    # the label guards; cond-suffix adr/ldr label and
    # ldreq =value far forms bypass the AUDIT425/352
    # verification; ldr =label/=expression with a far
    # pool loads the wrong register (only numeric
    # =value was verified); branch absolute
    # expressions (beq/cbz #abs+4) bypass the
    # AUDIT351 target verification and mis-encode;
    # comparison/logical immediate expressions wrap
    # their operands (#(1<<32)==0 encodes #0);
    # hex-count .fill/.space/.skip/.align fills and
    # fill expressions truncate to a byte; .altmacro
    # enables % substitution that defeats textual
    # guards. Strip // and @ comments outside string/
    # char literals first (exact forms keep their
    # bytes), then reject/verify the rest below.
    _out, _i, _n = [], 0, len(source)
    while _i < _n:
        _c = source[_i]
        if _c in '"\'':
            _j = _i + 1
            while _j < _n and source[_j] != _c:
                _j += 2 if source[_j] == '\\' else 1
            _out.append(source[_i:_j + 1])
            _i = _j + 1
        elif _c == '@' or source.startswith('//', _i):
            _j = source.find('\n', _i)
            if _j < 0:
                break
            _out.append('\n')
            _i = _j + 1
        else:
            _out.append(_c)
            _i += 1
    source = ''.join(_out)
    _nostr = re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'',
                    '""', source)
    if re.search(r"(?im)^\s*\.altmacro\b", _nostr):
        raise ValueError(
            f".altmacro form at {address:#x} "
            f"(%-substitution defeats guards silently)")
    for _m in re.finditer(r"[#=]\s*([^\s,\]}\n;]+)", _nostr):
        _tok = _m.group(1).replace('<<', '').replace('>>', '')
        if re.search(r"&&|\|\||==|!=|<=|>=|[<>!]", _tok):
            raise ValueError(
                f"comparison/logical expression {_m.group(0)} "
                f"at {address:#x} (operands wrap silently)")
    if re.search(
            r"(?im)^\s*(?:blx|bl|b(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|"
            r"ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?)\s+#"
            r"(?!\s*(?:0x[0-9a-f]+|[0-9]+)\s*$)", _nostr) or \
            re.search(
            r"(?im)^\s*cb[n]?z\s+r\d+\s*,\s*#"
            r"(?!\s*(?:0x[0-9a-f]+|[0-9]+)\s*$)", _nostr):
        raise ValueError(
            f"branch absolute-expression form at {address:#x} "
            f"(assembler mis-encodes the target silently)")
    # AUDIT352: assembling at an odd address silently
    # misaligns the literal pool and branch targets.
    if address & 1:
        raise ValueError(f"assembly address {address:#x} is odd")
    # AUDIT383: an immediate or literal value outside the
    # 32-bit range silently truncates in Keystone
    # (movs r0,#0x100000000 encodes movs r0,#0; the
    # ldr =value pool word wraps likewise). Reject any
    # #imm / =value outside [-2^31, 2^32). ubfx/sbfx
    # with lsb+width > 32 are architecturally
    # UNPREDICTABLE yet assemble silently; reject too.
    for m in re.finditer(
            r"[#=]\s*([+-]?(?:0x[0-9a-f]+|0b[01]+|[0-9]+))\b", source, re.I):
        v = int(m.group(1), 0)
        if not (-(1 << 31) <= v < (1 << 32)):
            raise ValueError(
                f"immediate {m.group(1)} outside 32-bit range "
                f"at {address:#x} (assembler truncates silently)")
    for m in re.finditer(
            r"(?im)^\s*[su]bfx\s+r\d+\s*,\s*r\d+\s*,\s*"
            r"#\s*[+-]?(\d+)\s*,\s*#\s*[+-]?(\d+)\s*$", source):
        if int(m.group(1)) + int(m.group(2)) > 32:
            raise ValueError(
                f"bitfield lsb+width {m.group(1)}+{m.group(2)} "
                f"exceeds 32 at {address:#x} (UNPREDICTABLE)")
    # AUDIT408: post-indexed load/store offsets are imm8
    # (-255..255); Keystone silently wraps larger values
    # modulo 256 (ldr r0,[r1],#256 encodes #0). Reject.
    for m in re.finditer(r"\]\s*,\s*#\s*([+-]?(?:0x[0-9a-f]+|[0-9]+))",
                         source, re.I):
        if not (-255 <= int(m.group(1), 0) <= 255):
            raise ValueError(
                f"post-index offset {m.group(1)} outside "
                f"-255..255 at {address:#x} "
                f"(assembler truncates silently)")
    # AUDIT420: numeric adr / add rd,pc,#imm are ADR
    # pseudo-forms in Keystone: outside the narrow
    # 0..1020 step-4 window (or unaligned/negative)
    # the offset silently wraps modulo 4096 into a
    # subw (adr r0,#4096 -> subw r0,pc,#4; adr
    # r0,#6 -> subw r0,pc,#0xffe). Reject the numeric
    # forms; label adr and explicit addw/subw rd,pc
    # encode exactly and stay allowed.
    if re.search(r"(?im)^\s*adr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+(?:r\d+|lr|sp|ip|fp|sl)\s*,\s*#",
                 source) or re.search(
            r"(?im)^\s*add(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+(?:r\d+|lr)\s*,\s*pc\s*,\s*#",
            source):
        raise ValueError(
            f"numeric adr/add-pc immediate at {address:#x} "
            f"(assembler wraps offset modulo 4096 silently; "
            f"use label adr or addw/subw)")
    if re.search(r"(?im)^\s*(?:str|strb|strh)"
                 r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+(?:r\d+|lr|pc|sp)\s*,\s*"
                 r"[A-Za-z_][\w$.]*\s*$", source):
        raise ValueError(
            f"store label form at {address:#x} "
            f"(assembler wraps PC offset silently; "
            f"use =value literal pool)")
    # AUDIT428: swp/swpb (ARM-state only) encode as
    # unrelated Thumb bytes, .byte/.hword/.short with a
    # label operand emit zero, and #:lower16:/#:upper16:
    # immediates emit zero. Reject all three; .word
    # label encodes the exact address and stays allowed.
    if re.search(r"(?im)^\s*swpb?(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s", source) or \
            re.search(r"#:(?:lower|upper)16:", source) or \
            re.search(r"(?im)^\s*\.(?:byte|hword|short)\s+"
                      r"(?:[A-Za-z_][\w$.]*|[^;\n]*,\s*[A-Za-z_][\w$.]*)",
                      source):
        raise ValueError(
            f"swp/lower16/data-label form at {address:#x} "
            f"(assembler emits wrong/zero bytes silently)")
    # AUDIT431: more silent/crashing forms. .2byte with a
    # label emits zero (AUDIT428 missed it); .quad/.8byte
    # with a label aborts the process (LLVM relocation
    # error); .zero with a negative count segfaults and
    # .align with a negative exponent raises FPE; .fill
    # with a negative count silently vanishes; overflow
    # expressions in data directives vanish (.hword
    # 1<<16 emits nothing) or wrap (.quad 1<<64 emits 1;
    # .fill value 1<<16 emits zero); .arm/.code 32
    # silently switch to ARM-state encoding. Reject all;
    # numeric data, .word/.4byte label+-numeric (exact),
    # .align 2/.balign 4 and .thumb stay allowed.
    if re.search(r"(?im)^\s*\.arm\b", source) or \
            re.search(r"(?im)^\s*\.code\s+(?!16\b)\d+", source) or \
            re.search(r"(?im)^\s*\.(?:2byte|quad|8byte)\s+"
                      r"(?:[A-Za-z_][\w$.]*|[^;\n]*,\s*[A-Za-z_][\w$.]*)",
                      source):
        raise ValueError(
            f"arm-mode/2byte/quad-label form at {address:#x} "
            f"(assembler emits wrong/zero bytes or crashes)")
    for m in re.finditer(
            r"(?im)^\s*\.(fill|zero|space|skip|align|balign|"
            r"p2align)\s+([^\n;]+)$", source):
        kind, args = m.group(1).lower(), m.group(2).strip()
        first = args.split(',')[0].strip()
        if not re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", first, re.I):
            raise ValueError(
                f".{kind} non-numeric count {first} at "
                f"{address:#x} (assembler may crash/vanish)")
        count = int(first, 0)
        limit = 16 if kind in ('align', 'p2align') else 1 << 20
        if not (0 <= count <= limit):
            raise ValueError(
                f".{kind} count {first} out of range at "
                f"{address:#x} (assembler crashes/vanishes)")
        if kind == 'fill' and not re.fullmatch(
                r"-?(?:0x[0-9a-f]+|[0-9]+)\s*,\s*"
                r"(?:0x[0-9a-f]+|[0-9]+)\s*,\s*"
                r"-?(?:0x[0-9a-f]+|[0-9]+)", args, re.I):
            raise ValueError(
                f".fill non-numeric operands {args} at "
                f"{address:#x} (assembler truncates silently)")
    for m in re.finditer(
            r"(?im)^\s*\.(byte|hword|short|word|long|2byte|"
            r"4byte|quad|8byte)\s+([^\n;]+)$", source):
        for tok in m.group(2).split(','):
            tok = tok.strip()
            if re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", tok, re.I) or \
                    re.fullmatch(r"[A-Za-z_][\w$.]*", tok) or \
                    (m.group(1).lower() in ('word', '4byte') and
                     re.fullmatch(r"[A-Za-z_][\w$.]*\s*[+-]\s*"
                                  r"(?:0x[0-9a-f]+|[0-9]+)", tok, re.I)):
                continue
            raise ValueError(
                f".{m.group(1)} expression {tok} at {address:#x} "
                f"(assembler vanishes/wraps silently)")
    # AUDIT437: .text segfaults Keystone, .uleb128/
    # .sleb128 with a label abort the process (huge
    # values hang), .incbin/.include silently emit
    # nothing, leading-zero literals are octal
    # (#010 encodes 8), and .align/.balign fill
    # values truncate to a byte. Reject all; .data,
    # .global, .thumb_func and in-range fills stay
    # allowed.
    if re.search(r"(?im)^\s*\.(?:text|incbin|include|"
                 r"uleb128|sleb128)\b", source):
        raise ValueError(
            f"text/incbin/include/leb128 form at {address:#x} "
            f"(assembler crashes or emits nothing silently)")
    if re.search(r"(?<![\w.])0[0-9]+\b", source):
        raise ValueError(
            f"leading-zero literal at {address:#x} "
            f"(assembler reads it as octal silently)")
    for m in re.finditer(
            r"(?im)^\s*\.(align|balign|p2align)\s+"
            r"(?:0x[0-9a-f]+|[0-9]+)\s*,\s*([^\n;]+)$",
            source, re.I):
        fill = int(m.group(2).strip(), 0) if re.fullmatch(
            r"-?(?:0x[0-9a-f]+|[0-9]+)", m.group(2).strip(),
            re.I) else -1
        if not (0 <= fill <= 255):
            raise ValueError(
                f".{m.group(1)} fill {m.group(2)} out of range "
                f"at {address:#x} (assembler truncates silently)")
    # AUDIT441: symbol values bypass the AUDIT383
    # immediate range guard (.set VAL,0x100000000 then
    # mov r0,#VAL encodes #0; .word VAL vanishes;
    # expression RHS 1<<32 truncates likewise), .rept
    # with a negative count emits the body once and a
    # huge count hangs, .err/.error are silently
    # ignored, and .bss/.comm/.lcomm section switches
    # are ignored while following bytes still emit.
    # Reject all; in-range numeric or label symbol
    # values and bounded .rept stay allowed.
    if re.search(r"(?im)^\s*\.(?:err|error|bss|comm|lcomm)\b",
                 source):
        raise ValueError(
            f"err/section form at {address:#x} "
            f"(assembler ignores it silently)")
    for m in re.finditer(
            r"(?im)^\s*(?:\.(?:set|equ|equiv)\s+[A-Za-z_][\w$.]*\s*,|"
            r"[A-Za-z_][\w$.]*\s*=)\s*([^\n;]+)$", source):
        rhs = m.group(1).strip()
        if re.fullmatch(r"[A-Za-z_][\w$.]*", rhs):
            continue
        if not re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", rhs, re.I) \
                or not (-(1 << 31) <= int(rhs, 0) < (1 << 32)):
            raise ValueError(
                f"symbol value {rhs} at {address:#x} "
                f"(assembler truncates silently)")
    for m in re.finditer(r"(?im)^\s*\.rept\s+([^\n;]+)$", source):
        tok = m.group(1).strip()
        if not re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", tok, re.I) \
                or not (0 <= int(tok, 0) <= 10000):
            raise ValueError(
                f".rept count {tok} at {address:#x} "
                f"(assembler emits once or hangs)")
    # AUDIT447: probe round 9. .space/.skip fill values
    # truncate to a byte (.space 4,0x1234 emits 0x34 x4),
    # .balignw fill truncates to 16 bits and .balignl
    # aborts the process, .float/.double overflow to inf
    # silently, `. = .+N` zero-fills a gap (odd N also
    # misaligns following code), lsr/asr/ror #0 in a
    # shifted-register operand drops the shift (written
    # #0 means 32), symbol expressions wrap/vanish
    # (.set VAL,0xffffffff then mov r0,#VAL+1 encodes
    # #0, .word VAL+0x200 and ldr =VAL+1 vanish,
    # .word label+-0x100000000 wraps), and writeback
    # with base==destination (ldr r0,[r0,#4]!,
    # stmia r0!,{r0}) is UNPREDICTABLE yet encodes.
    # Reject all; in-range fills/expressions, lsl #0,
    # .ascii/.asciz, .macro/.irp/.if (guards still see
    # the body text) stay allowed.
    if re.search(r"(?im)^\s*\.(?:float|double|single|"
                 r"balignw|balignl)\b", source) or \
            re.search(r"(?im)^\s*\.\s*=", source) or \
            re.search(r",\s*(?:lsr|asr|ror)\s+#0x?0*\b",
                      source, re.I):
        raise ValueError(
            f"float/balign/location/shift0 form at {address:#x} "
            f"(assembler truncates/drops silently)")
    for m in re.finditer(
            r"(?im)^\s*\.(space|skip)\s+(?:0x[0-9a-f]+|[0-9]+)\s*,\s*([^\n;]+)$",
            source):
        fill = m.group(2).strip()
        if not re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", fill, re.I) \
                or not (0 <= int(fill, 0) <= 255):
            raise ValueError(
                f".{m.group(1)} fill {fill} out of range "
                f"at {address:#x} (assembler truncates silently)")
    symbols = {}
    for m in re.finditer(
            r"(?im)^\s*(?:\.(?:set|equ|equiv)\s+([A-Za-z_][\w$.]*)\s*,|"
            r"([A-Za-z_][\w$.]*)\s*=)\s*(-?(?:0x[0-9a-f]+|[0-9]+))\s*$",
            source):
        symbols[m.group(1) or m.group(2)] = int(m.group(3), 0)
    for m in re.finditer(
            r"[#=]([A-Za-z_][\w$.]*)\s*([+-])\s*"
            r"(0x[0-9a-f]+|[0-9]+)\b", source, re.I):
        if m.group(1) in symbols:
            v = symbols[m.group(1)] + int(m.group(3), 0) * \
                (1 if m.group(2) == '+' else -1)
            if not (-(1 << 31) <= v < (1 << 32)):
                raise ValueError(
                    f"symbol expression {m.group(0)} wraps "
                    f"at {address:#x} (assembler truncates silently)")
    for m in re.finditer(
            r"(?im)^\s*\.(?:word|4byte)\s+([^\n;]+)$", source):
        for tok in m.group(1).split(','):
            em = re.fullmatch(
                r"([A-Za-z_][\w$.]*)\s*([+-])\s*"
                r"(0x[0-9a-f]+|[0-9]+)", tok.strip(), re.I)
            if not em:
                continue
            off = int(em.group(3), 0) * \
                (1 if em.group(2) == '+' else -1)
            if em.group(1) in symbols:
                v = symbols[em.group(1)] + off
                if not (-(1 << 31) <= v < (1 << 32)):
                    raise ValueError(
                        f".word symbol expression {tok.strip()} "
                        f"vanishes at {address:#x}")
            elif abs(off) > 0xFFFF:
                raise ValueError(
                    f".word label offset {tok.strip()} wraps "
                    f"at {address:#x} (assembler truncates silently)")
    for m in re.finditer(
            r"(?im)^\s*(?:stm|stmia|stmea|stmdb|stmfd)"
            r"(?:\.w)?\s+(r\d+|sp|lr|pc)!\s*,\s*\{([^{}]*)\}",
            source):
        base = {'sp': 13, 'lr': 14, 'pc': 15}.get(
            m.group(1).lower(),
            int(m.group(1)[1:]) if m.group(1)[1:].isdigit()
            else -1)
        regs = []
        _alias447 = {'sp': 13, 'lr': 14, 'pc': 15,
                     'ip': 12, 'fp': 11, 'sl': 10}
        for tok in m.group(2).split(','):
            tok = tok.strip().lower()
            rm = re.fullmatch(
                r"(r\d+|sp|lr|pc|ip|fp|sl)-"
                r"(r\d+|sp|lr|pc|ip|fp|sl)", tok)
            if rm:
                _lo = _alias447.get(rm.group(1)) or int(
                    rm.group(1)[1:])
                _hi = _alias447.get(rm.group(2)) or int(
                    rm.group(2)[1:])
                regs.extend(range(_lo, _hi + 1))
            elif re.fullmatch(r"r\d+|sp|lr|pc|ip|fp|sl", tok):
                regs.append(_alias447[tok] if tok in _alias447
                            else int(tok[1:]))
        if base in regs:
            raise ValueError(
                f"stm writeback base in list at {address:#x} "
                f"(UNPREDICTABLE, assembler encodes silently)")
    if re.search(
            r"(?im)^\s*ldr(?:b|h|sb|sh)?(?:\.w)?\s+"
            r"(r\d+|sp|lr|pc)\s*,\s*\[\1\b[^\]]*\]\s*(!|,)",
            source) or re.search(
            r"(?im)^\s*str(?:b|h)?(?:\.w)?\s+"
            r"(r\d+|sp|lr|pc)\s*,\s*\[\1\b[^\]]*\]\s*!",
            source):
        raise ValueError(
            f"writeback base==destination at {address:#x} "
            f"(UNPREDICTABLE, assembler encodes silently)")
    # AUDIT453: probe round 10. Immediate expressions
    # wrap silently (mov r0,#1<<32 and #0xffffffff+1
    # encode #0; #A*16 with A=0x10000000 wraps),
    # adr/ldr label+offset bypasses the AUDIT425 label
    # verification and wraps far targets, cbz
    # label+offset bypasses the strict truncation
    # guard, and ldr =label+-2^32 wraps the pool word.
    # Evaluate constant immediate expressions and
    # range-check the result; reject label+offset
    # branch/adr/ldr forms and large =label offsets.
    # Exact expressions (#1+2, #(1<<32)-1, #2*3+1)
    # and small =label offsets stay allowed.
    if re.search(r"(?im)^\s*(?:(?:adr|ldr|ldrb|ldrh)"
                 r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                 r"|cbz|cbnz)(?:\.[wn])?\s+"
                 r"(?:r\d+|lr|sp|pc|ip|fp|sl)\s*,\s*\(?\s*"
                 r"\.?[A-Za-z_][\w$.]*\s*[+-]", source):
        raise ValueError(
            f"label+offset adr/ldr/cbz form at {address:#x} "
            f"(assembler wraps far targets silently)")
    for m in re.finditer(r"=\s*\(?\s*(\.?[A-Za-z_][\w$.]*)\s*([+-])\s*"
                         r"(0x[0-9a-f]+|[0-9]+)\b", source, re.I):
        if m.group(1) not in symbols and \
                int(m.group(3), 0) > 0xFFFF:
            raise ValueError(
                f"=label offset {m.group(0)} wraps "
                f"at {address:#x} (assembler truncates silently)")
    import ast as _ast

    class _BadExpr(Exception):
        pass

    def _eval(node):
        if isinstance(node, _ast.Expression):
            return _eval(node.body)
        if isinstance(node, _ast.Constant) and \
                isinstance(node.value, int):
            return node.value
        if isinstance(node, _ast.Name):
            if node.id in symbols:
                return symbols[node.id]
            raise KeyError(node.id)
        if isinstance(node, _ast.UnaryOp) and isinstance(
                node.op, (_ast.UAdd, _ast.USub, _ast.Invert)):
            v = _eval(node.operand)
            return +v if isinstance(node.op, _ast.UAdd) else \
                -v if isinstance(node.op, _ast.USub) else ~v
        if isinstance(node, _ast.BinOp) and isinstance(
                node.op, (_ast.Add, _ast.Sub, _ast.Mult,
                          _ast.FloorDiv, _ast.Mod,
                          _ast.LShift, _ast.RShift,
                          _ast.BitAnd, _ast.BitOr, _ast.BitXor)):
            a, b = _eval(node.left), _eval(node.right)
            if isinstance(node.op, _ast.Add):
                return a + b
            if isinstance(node.op, _ast.Sub):
                return a - b
            if isinstance(node.op, _ast.Mult):
                return a * b
            if isinstance(node.op, (_ast.FloorDiv, _ast.Mod)):
                if b == 0:
                    raise _BadExpr('div0')
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                return q if isinstance(
                    node.op, _ast.FloorDiv) else a - q * b
            if isinstance(node.op, _ast.LShift):
                if not (0 <= b <= 4096):
                    raise _BadExpr('shift')
                return a << b
            if isinstance(node.op, _ast.RShift):
                if not (0 <= b <= 4096):
                    raise _BadExpr('shift')
                return a >> b
            if isinstance(node.op, _ast.BitAnd):
                return a & b
            if isinstance(node.op, _ast.BitOr):
                return a | b
            return a ^ b
        raise ValueError('expr')

    for m in re.finditer(r"[#=]([^,\]}\n;]+)", source):
        expr = m.group(1).strip()
        if not re.search(r"<<|>>|[*%&|^~]|(?<=[\w)])\s*[+-]\s*[\w(]"
                         r"|^[+(]", expr):
            continue
        if expr.startswith(("'", ':')):
            continue
        try:
            _tree = _ast.parse(
                expr.replace('/', '//'), mode='eval')
            value = _eval(_tree)
        except _BadExpr:
            raise ValueError(
                f"immediate expression #{expr} at "
                f"{address:#x} (assembler wraps the "
                f"shift/division silently)")
        except Exception:
            continue
        # AUDIT484: intermediate 32-bit wrap changes
        # the result ((0xffffffff+1)/2 encodes
        # 0x40000000, -5%3 encodes -2 C-style);
        # compare against a wrap-at-each-op eval.
        def _eval32(node):
            if isinstance(node, _ast.Expression):
                return _eval32(node.body)
            if isinstance(node, _ast.Constant) and \
                    isinstance(node.value, int):
                return node.value & 0xFFFFFFFF
            if isinstance(node, _ast.Name):
                if node.id in symbols:
                    return symbols[node.id] & 0xFFFFFFFF
                raise KeyError(node.id)
            if isinstance(node, _ast.UnaryOp) and isinstance(
                    node.op, (_ast.UAdd, _ast.USub,
                              _ast.Invert)):
                v = _eval32(node.operand)
                return (+v if isinstance(node.op, _ast.UAdd)
                        else -v if isinstance(
                            node.op, _ast.USub)
                        else ~v) & 0xFFFFFFFF
            if isinstance(node, _ast.BinOp):
                a, b = _eval32(node.left), _eval32(node.right)
                if isinstance(node.op, _ast.Add):
                    r = a + b
                elif isinstance(node.op, _ast.Sub):
                    r = a - b
                elif isinstance(node.op, _ast.Mult):
                    r = a * b
                elif isinstance(node.op, _ast.FloorDiv):
                    if b == 0:
                        raise _BadExpr('div0')
                    r = a // b
                elif isinstance(node.op, _ast.Mod):
                    if b == 0:
                        raise _BadExpr('div0')
                    r = a % b
                elif isinstance(node.op, _ast.LShift):
                    r = a << b if b <= 4096 else 0
                elif isinstance(node.op, _ast.RShift):
                    r = a >> b if b <= 4096 else 0
                elif isinstance(node.op, _ast.BitAnd):
                    r = a & b
                elif isinstance(node.op, _ast.BitOr):
                    r = a | b
                elif isinstance(node.op, _ast.BitXor):
                    r = a ^ b
                else:
                    raise ValueError('expr')
                return r & 0xFFFFFFFF
            raise ValueError('expr')

        try:
            _wrapped = _eval32(_tree)
        except _BadExpr:
            raise ValueError(
                f"immediate expression #{expr} wraps "
                f"at {address:#x} (assembler truncates "
                f"silently)")
        except Exception:
            _wrapped = value & 0xFFFFFFFF
        if not (-(1 << 31) <= value < (1 << 32)) or \
                _wrapped != value & 0xFFFFFFFF:
            raise ValueError(
                f"immediate expression #{expr} wraps "
                f"at {address:#x} (assembler truncates silently)")
    # AUDIT456: probe round 11. A label prefix
    # (x: adr r0,#4096), semicolon separator
    # (nop; swp ...) or block comment (/*c*/ adr ...)
    # bypasses every line-anchored guard above (adr
    # wrap, swp garbage, cbz truncation, .arm switch,
    # .hword vanish all encode silently); 0b literals
    # wrap past 32 bits (AUDIT383 missed them, fixed
    # there); =expressions vanish/wrap the pool word
    # (ldr =1<<32, =A*16; AUDIT453 eval extended to
    # =); bl/blx label+offset wraps past +-16MiB;
    # symbol redefinition defeats the expression
    # checks (symbols dict is last-wins, Keystone
    # uses the value at the use site); ip/fp/sl
    # aliases defeat the duplicate-list (fixed
    # there) and writeback guards; ldrd/strd
    # writeback base in the pair and strex rd
    # overlap are UNPREDICTABLE yet encode
    # (non-consecutive pairs are shipped practice
    # and stay allowed); A-profile/coprocessor/VFP-double/
    # NEON forms (setend/rfe/srs/hvc, mrc/mcr/ldc/
    # stc, vadd.f64/vpush {d0}/vadd.i8 q0) encode
    # silently but fault on the M-class target.
    # Reject all; one instruction per line, label
    # alone on its line, quoted semicolons, in-range
    # 0b, bl label, ldrd pair, strex
    # distinct regs and single-precision VFP stay
    # allowed.
    _stripped = re.sub(r'"(?:[^"\\]|\\.)*"', '""', source)
    if ';' in _stripped or '/*' in _stripped:
        raise ValueError(
            f"semicolon/block-comment form at {address:#x} "
            f"(bypasses line-anchored guards silently; "
            f"one instruction per line)")
    for _line in _stripped.splitlines():
        _lm = re.match(r"[ \t]*\.?[A-Za-z_][\w$.]*[ \t]*:[ \t]*(.*)$",
                       _line)
        if _lm and _lm.group(1) and not _lm.group(1).startswith(
                ('@', '//')):
            raise ValueError(
                f"label-prefixed instruction at {address:#x} "
                f"(bypasses line-anchored guards silently; "
                f"label alone on its line)")
    if re.search(r"(?im)^\s*(?:bl|blx|b[a-z]{0,2})"
                 r"(?:\.[wn])?\s+\(?\s*\.?[A-Za-z_][\w$.]*\s*[+-]", source):
        raise ValueError(
            f"branch label+offset form at {address:#x} "
            f"(assembler wraps far targets silently)")
    _seen_sym = {}
    for m in re.finditer(
            r"(?im)^\s*(?:\.(?:set|equ|equiv)\s+([A-Za-z_][\w$.]*)\s*,|"
            r"([A-Za-z_][\w$.]*)\s*=)\s*"
            r"(-?(?:0x[0-9a-f]+|[0-9]+))\s*$", source):
        _name, _val = m.group(1) or m.group(2), int(m.group(3), 0)
        if _name in _seen_sym and _seen_sym[_name] != _val:
            raise ValueError(
                f"symbol {_name} redefined at {address:#x} "
                f"(expression guards would use the wrong value)")
        _seen_sym[_name] = _val
    if re.search(r"(?im)^\s*(?:setend|rfe|srs|hvc|mrc|mcr|"
                 r"mcrr|mrrc|cdp|ldc|stc)"
                 r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.\w+)*\b(?!\s*:)",
                 source) or re.search(
            r"(?im)^\s*v\w+(?:\.\w+)*\s+[^\n]*\b[dq]\d+\b",
            source):
        raise ValueError(
            f"A-profile/coprocessor/VFP-double form at "
            f"{address:#x} (encodes silently, faults on "
            f"the M-class target)")
    _alias = {'sp': 13, 'lr': 14, 'pc': 15,
              'ip': 12, 'fp': 11, 'sl': 10}

    def _reg(tok):
        tok = tok.lower()
        return _alias[tok] if tok in _alias else int(tok[1:])
    _regpat = r"(r\d+|sp|lr|pc|ip|fp|sl)"
    for m in re.finditer(
            r"(?im)^\s*ldr(?:b|h|sb|sh)?(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat
            + r"\s*,\s*\[" + _regpat + r"\b[^\]]*\]\s*(!|,)",
            source):
        if _reg(m.group(1)) == _reg(m.group(2)):
            raise ValueError(
                f"writeback base==destination (alias) at "
                f"{address:#x} (UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*str(?:b|h)?(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat
            + r"\s*,\s*\[" + _regpat + r"\b[^\]]*\]\s*!",
            source):
        if _reg(m.group(1)) == _reg(m.group(2)):
            raise ValueError(
                f"writeback base==destination (alias) at "
                f"{address:#x} (UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*(?:stm|ldm)(?:ia|ea|db|fd|ib|ed|da|fa)?"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat + r"!\s*,\s*\{([^{}]*)\}",
            source):
        _regs = []
        for _tok in m.group(2).split(','):
            _tok = _tok.strip().lower()
            _rm = re.fullmatch(
                r"(r\d+|sp|lr|pc|ip|fp|sl)-"
                r"(r\d+|sp|lr|pc|ip|fp|sl)", _tok)
            if _rm:
                _regs.extend(range(_reg(_rm.group(1)),
                                   _reg(_rm.group(2)) + 1))
            elif re.fullmatch(r"r\d+|sp|lr|pc|ip|fp|sl", _tok):
                _regs.append(_reg(_tok))
        if _reg(m.group(1)) in _regs:
            raise ValueError(
                f"stm/ldm writeback base in list at "
                f"{address:#x} (UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*(ldrd|strd)(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat
            + r"\s*,\s*" + _regpat + r"\s*,\s*\["
            + _regpat + r"\b[^\]]*\]\s*(!?)", source):
        _rt, _rt2, _rn = (_reg(m.group(2)), _reg(m.group(3)),
                          _reg(m.group(4)))
        if (m.group(1) == 'ldrd' and _rt == _rt2) or \
                (m.group(5) and _rn in (_rt, _rt2)):
            raise ValueError(
                f"{m.group(1)} pair/writeback form at "
                f"{address:#x} (UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*strex(?:b|h)?(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat + r"\s*,\s*"
            + _regpat + r"\s*,\s*\[" + _regpat + r"\b",
            source):
        if _reg(m.group(1)) in (_reg(m.group(2)),
                                _reg(m.group(3))):
            raise ValueError(
                f"strex rd overlap at {address:#x} "
                f"(UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*strexd(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat + r"\s*,\s*"
            + _regpat + r"\s*,\s*" + _regpat + r"\s*,\s*\["
            + _regpat + r"\b", source):
        _a, _b, _c, _rn = (_reg(m.group(1)), _reg(m.group(2)),
                           _reg(m.group(3)), _reg(m.group(4)))
        if _c != _b + 1 or _a in (_b, _c, _rn):
            raise ValueError(
                f"strexd pair/rd form at {address:#x} "
                f"(UNPREDICTABLE)")
    for m in re.finditer(
            r"(?im)^\s*ldrexd(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+" + _regpat + r"\s*,\s*"
            + _regpat + r"\s*,\s*\[" + _regpat + r"\b",
            source):
        if _reg(m.group(2)) != _reg(m.group(1)) + 1:
            raise ValueError(
                f"ldrexd pair form at {address:#x} "
                f"(UNPREDICTABLE)")
    # AUDIT463: probe round 12. .L-prefixed and
    # $-suffixed label prefixes bypass the AUDIT456
    # label-prefix guard, and .L label references
    # bypass the cbz strict / adr-ldr verification /
    # label+offset guards (cbz .Lfar truncates, adr
    # .Lfar wraps); the .n width suffix and IT-block
    # condition suffixes bypass the adr/swp/
    # writeback/stm/ldrd/strex/A-profile guards
    # (adr.n, it eq + adreq/ldreq/stmeq encode the
    # wrapped/UNPREDICTABLE forms); space/plus/paren
    # immediates (# 0x100000000, #+..., #(...)
    # wrap past the AUDIT383/453 guards, as do
    # ubfx/post-index #+ forms; parameterized
    # .macro arguments and .irp substitution defeat
    # every textual guard (macro arg 0x100000000
    # encodes #0); .equiv symbols bypass the symbol
    # guards and redefinition is first-wins silent;
    # .inst/.inst.n/.inst.w vanish (0 bytes);
    # .p2alignw fill truncates, .p2alignl crashes,
    # 3-arg .align max-skip silently skips the
    # alignment; .cpu/.arch switch to ARM-state
    # encoding and .fpu enables NEON silently;
    # pop/ldm with sp in the list and long-multiply
    # rdlo==rdhi are UNPREDICTABLE yet encode.
    # Reject all; .L/x$ labels alone, # 5/#+5,
    # parameterless .macro, in-range .equiv,
    # distinct long-multiply pair, pop {r0,lr} and
    # IT moveq/orrne stay allowed.
    if re.search(r"(?im)^\s*\.(?:inst|cpu|arch|fpu|"
                 r"p2alignw|p2alignl|irp|irpc)\b", source) or \
            re.search(r"(?im)^[ \t]*\.macro[ \t]+\w+[ \t]+\S",
                      source) or \
            re.search(r"(?im)^\s*\.(?:align|balign|p2align)"
                      r"\s+[^\n;]*,[^\n;]*,", source):
        raise ValueError(
            f"inst/cpu/arch/fpu/p2align/macro-arg form at "
            f"{address:#x} (assembler vanishes, crashes, "
            f"switches state or defeats guards silently)")
    if re.search(r"(?im)^\s*(?:pop|ldm(?:ia|ea|db|fd|ib|ed|da|fa)?)"
                 r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                 r"(?:\.[wn])?\s+(?:r\d+|sp|lr|pc|ip|fp|sl)!?\s*,?\s*"
                 r"\{[^}]*\b(?:sp|r13)\b", source) or \
            re.search(r"(?im)^\s*pop(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                      r"(?:\.[wn])?\s*\{[^}]*\b(?:sp|r13)\b", source):
        raise ValueError(
            f"pop/ldm sp-in-list at {address:#x} "
            f"(UNPREDICTABLE, assembler encodes silently)")
    for m in re.finditer(
            r"(?im)^\s*(?:smlal|umlal|smull|umull|umaal)"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
            r"(?:\.[wn])?\s+" + _regpat + r"\s*,\s*" + _regpat
            + r"\s*,", source):
        if _reg(m.group(1)) == _reg(m.group(2)):
            raise ValueError(
                f"long-multiply rdlo==rdhi at {address:#x} "
                f"(UNPREDICTABLE, assembler encodes silently)")
    # AUDIT470: probe round 13. $-containing label
    # references (adr/cbz/ldr a$b far, bl a$b+offset,
    # ldr =a$b+2^32) bypass the label guards above
    # (label charset extended there); adr ip/fp/sl
    # numeric and label forms bypass the AUDIT420/
    # 425 guards (alias regs added there); pop
    # {r13} is sp-in-list via the r13 spelling
    # (AUDIT463 regex extended); ubfx/sbfx hex,
    # binary, symbol and expression lsb/width
    # (AUDIT383 only saw decimal) encode
    # lsb+width>32 UNPREDICTABLE; post-index
    # expression offsets (#200+100) wrap modulo
    # 256 past the AUDIT408 literal check; and
    # float-like immediates (#1.5, #2e3, #0x1p4,
    # ldr =1.5) silently encode #0 / drop the pool
    # word. Reject all; near $ labels, adr ip
    # label in range, ubfx #0x8,#0x8, post-index
    # #100+100 and pop {r15} stay allowed.
    if re.search(
            r"[#=]\s*[+-]?(?:\d+\.\d*|\.\d+|"
            r"\d+(?:\.\d*)?[eE][+-]?\d+|"
            r"0[xX][0-9a-fA-F]+(?:\.[0-9a-fA-F]*)?[pP][+-]?\d+|"
            r"0[xX][0-9a-fA-F]*\.[0-9a-fA-F]+)",
            _stripped):
        raise ValueError(
            f"float-like immediate at {address:#x} "
            f"(assembler encodes #0 / drops pool silently)")
    for m in re.finditer(
            r"(?im)^\s*[su]bfx(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|"
            r"ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+"
            r"(?:r\d+|sp|lr|pc|ip|fp|sl)\s*,\s*"
            r"(?:r\d+|sp|lr|pc|ip|fp|sl)\s*,\s*"
            r"#([^,\n;]+),\s*#([^\n;]+)$", source):
        try:
            _lsb = _eval(_ast.parse(
                m.group(1).strip().replace('/', '//'),
                mode='eval'))
            _wid = _eval(_ast.parse(
                m.group(2).strip().replace('/', '//'),
                mode='eval'))
        except _BadExpr:
            raise ValueError(
                f"bitfield expression at {address:#x} "
                f"(assembler wraps the shift silently)")
        except Exception:
            continue
        if _lsb + _wid > 32:
            raise ValueError(
                f"bitfield lsb+width {_lsb}+{_wid} "
                f"exceeds 32 at {address:#x} (UNPREDICTABLE)")
    for m in re.finditer(r"\]\s*,\s*#([^\n;@]+)$",
                         source, re.M):
        _expr = m.group(1).split('//')[0].strip()
        if not re.search(r"<<|>>|[*%&|^~]|(?<=[\w)])\s*[+-]"
                         r"\s*[\w(]|^[+(]", _expr):
            continue
        try:
            _off = _eval(_ast.parse(
                _expr.replace('/', '//'), mode='eval'))
        except _BadExpr:
            raise ValueError(
                f"post-index offset expression {_expr} "
                f"at {address:#x} (assembler wraps "
                f"the shift silently)")
        except Exception:
            continue
        if not (-255 <= _off <= 255):
            raise ValueError(
                f"post-index offset expression {_expr} "
                f"outside -255..255 at {address:#x} "
                f"(assembler truncates silently)")
    # AUDIT484: probe round 15. Plain branch to a
    # label/symbol beyond range wraps silently
    # (bl/b/beq/blx far via .rept+.space, bl
    # symbol far; only absolute # and label+offset
    # were verified); ldrsb/ldrsh/pld/pli/vldr/
    # ldrd label far loads the wrong register/
    # offset (adr_lines extended below); strd/
    # vstr label stores to a wrapped PC offset;
    # .quad/.8byte numeric >= 2^64 hangs Keystone
    # and < -2^63 wraps; .value label emits zero;
    # rfeia/srsia/srsdb suffixes and legacy
    # f*-double forms (fldmiax {d0}, faddd,
    # fmdrr) bypass the A-profile/VFP-double
    # guard; cbz/cbnz . encodes +128; strd
    # Rt==Rt2 is UNPREDICTABLE (strd r0,r0 is
    # shipped practice and stays allowed);
    # shift/division immediate expressions wrap
    # (fixed in the evaluator above); and a
    # source emitting zero bytes (.if 0, .ifdef,
    # empty macro/rept) silently drops code.
    # Reject/verify all; near branches, in-range
    # .quad, .value numeric, flds/fadds single,
    # b/bl/beq . and exact expressions stay
    # allowed.
    for m in re.finditer(
            r"(?im)^\s*\.(quad|8byte)\s+([^\n;]+)$", source):
        for tok in m.group(2).split(','):
            tok = tok.strip()
            if re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)",
                            tok, re.I) and not (
                    -(1 << 63) <= int(tok, 0) < (1 << 64)):
                raise ValueError(
                    f".{m.group(1)} value {tok} out of "
                    f"64-bit range at {address:#x} "
                    f"(assembler hangs/wraps silently)")
    if re.search(r"(?im)^\s*\.value\s+"
                 r"(?:[A-Za-z_][\w$.]*|[^;\n]*,\s*"
                 r"[A-Za-z_][\w$.]*)", source) or \
            re.search(r"(?im)^\s*(?:rfe|srs)"
                      r"(?:ia|ib|da|db|fa|ea|ed|fd)"
                      r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|"
                      r"ge|lt|gt|le|al|hs|lo)?\b", source) or \
            re.search(r"(?im)^\s*f(?:ldm|stm)\w*\s+"
                      r"[^\n]*\{[^}]*\bd\d+", source) or \
            re.search(r"(?im)^\s*f\w*d\s+[^\n]*"
                      r"\bd\d+\b", source) or \
            re.search(r"(?im)^\s*(?:fmdrr|fmrrd)\b",
                      source) or \
            re.search(r"(?im)^\s*cb[n]?z\s+r\d+\s*,"
                      r"\s*\.\s*$", source):
        raise ValueError(
            f"value-label/rfe-srs/f-double/cbz-dot "
            f"form at {address:#x} (assembler emits "
            f"zero, wraps or faults on M-class)")
    if re.search(r"(?im)^\s*strd(?:eq|ne|cs|cc|mi|pl|vs|vc|"
                 r"hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?\s+"
                 r"(?:r\d+|lr|pc|sp|ip|fp|sl)\s*,\s*"
                 r"(?:r\d+|lr|pc|sp|ip|fp|sl)\s*,\s*"
                 r"\.?[A-Za-z_][\w$.]*\s*$", source) or \
            re.search(r"(?im)^\s*vstr(?:eq|ne|cs|cc|mi|pl|"
                      r"vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                      r"(?:\.[wn])?\s+s\d+\s*,\s*"
                      r"\.?[A-Za-z_][\w$.]*\s*$", source):
        raise ValueError(
            f"store label form at {address:#x} "
            f"(assembler wraps PC offset silently; "
            f"use =value literal pool)")
    _branch_wanted = []
    _depth = 0
    for _line in source.splitlines():
        _low = _line.strip().lower()
        if re.match(r"\.(?:macro|if|ifdef|ifndef|rept)\b",
                    _low):
            _depth += 1
            continue
        if re.match(r"\.(?:endm|endif|endr)\b", _low):
            _depth = max(0, _depth - 1)
            continue
        _bm = re.match(
            r"(?i)[ \t]*(blx|bl|b(?:eq|ne|cs|cc|mi|pl|vs|"
            r"vc|hi|ls|ge|lt|gt|le|al|hs|lo)?)(?:\.[wn])?"
            r"[ \t]+\(?[ \t]*(\.?[A-Za-z_][\w$.]*)"
            r"[ \t]*\)?[ \t]*$", _line) or re.match(
            r"(?i)[ \t]*(cb[n]?z)(?:\.[wn])?[ \t]+"
            r"r\d+[ \t]*,[ \t]*\(?[ \t]*"
            r"(\.?[A-Za-z_][\w$.]*)[ \t]*\)?[ \t]*$",
            _line)
        if _bm and _bm.group(2).lower() not in (
                'r0', 'r1', 'r2', 'r3', 'r4', 'r5', 'r6',
                'r7', 'r8', 'r9', 'r10', 'r11', 'r12',
                'r13', 'r14', 'r15', 'sp', 'lr', 'pc',
                'ip', 'fp', 'sl'):
            if _depth:
                raise ValueError(
                    f"branch label inside macro/if/rept "
                    f"at {address:#x} (expansion defeats "
                    f"target verification silently)")
            _branch_wanted.append(
                (_bm.group(1).lower(), _bm.group(2)))
    # AUDIT491: probe round 16. Coprocessor
    # 2-suffix forms (mrc2/mcr2/mcrr2/mrrc2/cdp2/
    # ldc2/stc2) bypass the A-profile guard;
    # cps #mode and cpsie i,#mode are A-profile
    # mode changes; sel/vmov with pc/sp operand
    # are UNPREDICTABLE yet encode; non-ASCII
    # source crashes the Keystone binding with
    # UnicodeEncodeError; alias register ranges
    # (push {r0-sl,r5}) bypass the duplicate-list
    # guard (fixed there and in the stm check,
    # whose eager dict.get default also crashed
    # on {sp}/{lr}/{pc}/{ip} lists); adr/ldr to
    # a numeric symbol far wraps and the bl
    # variant decode wraps identically, masking
    # it (intended now taken from the symbol
    # table below); and emitted output over
    # 1MiB (.rept+.space expansion) makes the
    # verification passes a build-time DoS.
    # Reject all; cpsie/cpsid i/f, sel/vmov
    # ordinary regs, alias ranges without
    # duplicates, stm {lr} list and ASCII
    # comments stay allowed.
    if any(ord(_c) > 127 for _c in source):
        raise ValueError(
            f"non-ASCII source at {address:#x} "
            f"(assembler binding crashes)")
    if re.search(r"(?im)^\s*(?:mrc2|mcr2|mcrr2|mrrc2|"
                 r"cdp2|ldc2|stc2)"
                 r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|"
                 r"lt|gt|le|al|hs|lo)?(?:\.\w+)*\b",
                 source) or \
            re.search(r"(?im)^\s*cps(?:ie|id)?\b[^\n]*#",
                      source) or \
            re.search(r"(?im)^\s*sel(?:eq|ne|cs|cc|mi|pl|"
                      r"vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                      r"(?:\.[wn])?\s+(?:pc|sp|r13|r15)\s*,",
                      source) or \
            re.search(r"(?im)^\s*vmov(?:eq|ne|cs|cc|mi|pl|"
                      r"vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                      r"(?:\.[wn])?\s+[^\n]*\b(?:pc|sp|r13|"
                      r"r15)\b", source):
        raise ValueError(
            f"coproc2/cps-mode/sel-vmov-pc form at "
            f"{address:#x} (encodes silently, faults "
            f"or UNPREDICTABLE on the M-class target)")
    # AUDIT498: probe round 17. A NUL byte
    # truncates the source silently (following
    # code dropped); .end drops following code;
    # .data section switch makes .word label
    # emit zero and .rodata/.org/.app-file
    # switch/gap/hang silently (.org .+4
    # zero-fills like the rejected .=.+N,
    # .app-file hangs Keystone); s-register
    # duplicate lists (vpop/vstm/vldm/fldm
    # {s0,s0}) deduplicate silently (duplicate
    # guard extended above); vldm/vstm with pc
    # base is UNPREDICTABLE yet encodes.
    # Reject all; .abort/.warning/.list metadata,
    # .zero fill, vpush {s0-s3} and ordinary
    # vldm/vstm stay allowed.
    if "\x00" in source:
        raise ValueError(
            f"NUL byte in source at {address:#x} "
            f"(assembler truncates silently)")
    if re.search(r"(?im)^\s*\.(?:end|data|rodata|org|"
                 r"app-file)\b", source) or \
            re.search(r"(?im)^\s*(?:vldm|vstm|fldm|fstm)"
                      r"\w*\s+(?:pc|r15)!?\s*,", source):
        raise ValueError(
            f"end/section/org/app-file/vldm-pc form "
            f"at {address:#x} (assembler drops code, "
            f"emits zero, hangs or UNPREDICTABLE)")
    data, _ = Ks(KS_ARCH_ARM, KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN).asm(source, addr=address)
    if data is None:
        raise ValueError(f"assembly returned no bytes at {address:#x}: {source}")
    data = bytes(data)
    if not data:
        raise ValueError(
            f"assembly emitted no bytes at {address:#x} "
            f"(conditional/macro source drops code "
            f"silently): {source}")
    if len(data) > (1 << 20):
        raise ValueError(
            f"assembly emitted {len(data)} bytes at "
            f"{address:#x} (over the 1MiB pool-code "
            f"cap; expansion defeats verification)")
    if _branch_wanted:
        _labels = sorted({lab for _, lab in _branch_wanted
                          if lab not in symbols})
        _intended = {}
        if _labels:
            _variant = (source + "\n.ltorg\n.balign 4\n"
                        + "\n".join(f".word {lab}"
                                     for lab in _labels)
                        + "\n")
            _vdata, _ = Ks(
                KS_ARCH_ARM,
                KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN
                ).asm(_variant, addr=address)
            if _vdata is not None and \
                    len(_vdata) >= 4 * len(_labels):
                _tail = bytes(_vdata)[-4 * len(_labels):]
                for _i, _lab in enumerate(_labels):
                    _intended[_lab] = int.from_bytes(
                        _tail[4 * _i:4 * _i + 4], 'little')
        _canon = {'bcs': 'bhs', 'bcc': 'blo'}
        _wanted_br = Counter()
        import os as _os484
        for _kind, _lab in _branch_wanted:
            _kind = _canon.get(_kind, _kind)
            # cbz/cbnz truncation shipped in
            # W280-W292; like the AUDIT301 strict
            # guard, verify only in strict mode so
            # historical rebuilds stay identical.
            if _kind in ('cbz', 'cbnz') and _os484.environ.get(
                    'HYPERORCUS_STRICT_CBZ') != '1':
                continue
            _target = symbols.get(_lab,
                                  _intended.get(_lab))
            if _target is not None:
                _wanted_br[(_kind, _target & ~1)] += 1
        if _wanted_br:
            from capstone import (Cs, CS_ARCH_ARM,
                                  CS_MODE_THUMB,
                                  CS_MODE_MCLASS)
            _actual_br = Counter()
            for _ins in Cs(CS_ARCH_ARM,
                           CS_MODE_THUMB | CS_MODE_MCLASS
                           ).disasm(data, address):
                _k = _canon.get(
                    _ins.mnemonic.replace(".w", ""),
                    _ins.mnemonic.replace(".w", ""))
                if _k in ('b', 'bl') or re.fullmatch(
                        r"b(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|"
                        r"ls|ge|lt|gt|le|al|hs|lo)", _k):
                    if _ins.op_str.startswith('#'):
                        _actual_br[(_k, int(
                            _ins.op_str[1:], 0) & ~1)] += 1
                elif _k in ('cbz', 'cbnz') and \
                        '#' in _ins.op_str:
                    _actual_br[(_k, int(
                        _ins.op_str.split('#')[1],
                        0) & ~1)] += 1
            if any(k == 'blx' for k, _ in _wanted_br):
                for _off in range(0, len(data) - 3, 2):
                    _hw1 = int.from_bytes(
                        data[_off:_off + 2], 'little')
                    _hw2 = int.from_bytes(
                        data[_off + 2:_off + 4], 'little')
                    if _hw1 & 0xF800 == 0xF000 and \
                            _hw2 & 0xD001 == 0xC000:
                        _sgn = (_hw1 >> 10) & 1
                        _j1 = (_hw2 >> 13) & 1
                        _j2 = (_hw2 >> 11) & 1
                        _imm = ((_sgn << 24)
                                | ((1 - (_j1 ^ _sgn)) << 23)
                                | ((1 - (_j2 ^ _sgn)) << 22)
                                | ((_hw1 & 0x3FF) << 12)
                                | ((_hw2 & 0x7FE) << 1))
                        if _sgn:
                            _imm -= 1 << 25
                        _actual_br[('blx', (
                            address + _off + 4 + _imm)
                            & ~3)] += 1
            _missing_br = _wanted_br - _actual_br
            if _missing_br:
                raise ValueError(
                    f"branch label truncation at "
                    f"{address:#x}: "
                    f"{[(k, hex(v)) for k, v in _missing_br]}"
                    f" not encoded (assembler wraps far "
                    f"targets silently)")
    # Fixed dev applies this guard too: Keystone can widen a forward label
    # branch without re-resolving an earlier absolute BL/B.W operand. Reject
    # the resulting +2 target rather than emit an untested instruction entry.
    # AUDIT351: Keystone also silently mis-encodes absolute
    # conditional branches once they widen past the narrow
    # +-254 range (beq #abs and beq.w #abs both land wrong),
    # truncates cbz/cbnz #abs to +126, and wraps bl/blx #abs
    # beyond +-16MiB. Verify every absolute branch target,
    # keyed by mnemonic kind so a coincidental target from a
    # different branch cannot mask a mis-encoding.
    cond = r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)"
    wanted = Counter()
    for m in re.finditer(
            r"(?im)^\s*(blx|bl|b\.w|b|b" + cond + r"(?:\.w)?|cb[n]?z\s+r\d+\s*,)"
            r"\s*#\s*(0x[0-9a-f]+|[0-9]+)\s*$", source):
        kind = re.sub(r"\s.*", "", m.group(1).lower()).replace(".w", "")
        if kind == 'blx' and int(m.group(2), 0) % 4:
            raise ValueError(f"blx target {m.group(2)} not 4-aligned "
                             f"at {address:#x} (low bits drop silently)")
        wanted[(kind, int(m.group(2), 0) & ~1)] += 1
    if wanted:
        from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
        decoded = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(data, address)
        actual = Counter()
        for i in decoded:
            kind = i.mnemonic.replace(".w", "")
            if kind in ('b', 'bl') or re.fullmatch(r"b" + cond, kind):
                if i.op_str.startswith('#'):
                    actual[(kind, int(i.op_str[1:], 0) & ~1)] += 1
            elif kind in ('cbz', 'cbnz') and '#' in i.op_str:
                actual[(kind, int(i.op_str.split('#')[1], 0) & ~1)] += 1
        # Capstone does not decode blx #imm; decode the
        # BLX encoding (11110 S imm10 / 11101 J1 1 J2 imm10L
        # 0) directly so its target is verified too.
        if any(k == 'blx' for k, _ in wanted):
            for off in range(0, len(data) - 3, 2):
                hw1 = int.from_bytes(data[off:off + 2], 'little')
                hw2 = int.from_bytes(data[off + 2:off + 4], 'little')
                if hw1 & 0xF800 == 0xF000 and hw2 & 0xD001 == 0xC000:
                    s = (hw1 >> 10) & 1
                    j1, j2 = (hw2 >> 13) & 1, (hw2 >> 11) & 1
                    i1 = 1 - (j1 ^ s)
                    i2 = 1 - (j2 ^ s)
                    imm = (s << 24) | (i1 << 23) | (i2 << 22) \
                        | ((hw1 & 0x3FF) << 12) | ((hw2 & 0x7FE) << 1)
                    if s:
                        imm -= 1 << 25
                    target = (address + off + 4 + imm) & ~3
                    actual[('blx', target)] += 1
        missing = wanted - actual
        # AUDIT353: W273/W274/W276 shipped the mis-encoded
        # bhs.w #merge (fixed W277, do-not-flash). Historical
        # rebuilds of those exact images may opt out for
        # conditional branches only; every other kind and
        # every other generation stays guarded.
        import os as _os
        if missing and _os.environ.get(
                'HYPERORCUS_ALLOW_KNOWN_ABS_COND') == '1' and all(
                re.fullmatch(r"b" + cond, k) for k, _ in missing):
            missing = Counter()
        if missing:
            raise ValueError(f"assembler changed absolute branch targets at {address:#x}: "
                             f"{[(k, hex(v)) for k, v in missing]}; "
                             "use label branches or a narrow in-range target")
    # AUDIT351: .hword/.short/.word with an out-of-range
    # value silently emit zero bytes in Keystone (the data
    # simply vanishes, shifting every later label), and
    # .fill truncates its value byte. .byte/.long already
    # error. Reject out-of-range directive values outright.
    for m in re.finditer(
            r"(?im)^\s*\.(byte|hword|short|word|long)\s+([^\n;]+)$", source):
        bits = {'byte': 8, 'hword': 16, 'short': 16,
                'word': 32, 'long': 32}[m.group(1).lower()]
        for tok in m.group(2).split(','):
            tok = tok.strip()
            if re.fullmatch(r"-?(0x[0-9a-f]+|[0-9]+)", tok, re.I):
                v = int(tok, 0)
                if not (-(1 << (bits - 1)) <= v < (1 << bits)):
                    raise ValueError(
                        f".{m.group(1)} value {tok} out of {bits}-bit "
                        f"range at {address:#x} (assembler drops it silently)")
    for m in re.finditer(
            r"(?im)^\s*\.fill\s+(-?(?:0x[0-9a-f]+|\d+))\s*,\s*"
            r"((?:0x[0-9a-f]+|\d+))\s*,\s*(-?(?:0x[0-9a-f]+|\d+))",
            source, re.I):
        size, v = int(m.group(2), 0), int(m.group(3), 0)
        if size not in (1, 2, 4) or not (0 <= v < (1 << (8 * size))):
            raise ValueError(
                f".fill size/value {size}/{m.group(3)} out of range "
                f"at {address:#x} (assembler truncates silently)")
    # AUDIT352: a literal pool farther than the PC-relative
    # ldr range makes Keystone print "out of range
    # pc-relative fixup" to stderr yet still return bytes
    # with a wrong register/offset. Verify every
    # `ldr rN,=value` actually loads that value from the
    # emitted pool.
    wanted_lit = Counter(int(m.group(1), 0) & 0xFFFFFFFF
                           for m in re.finditer(
                               r"(?im)^\s*ldr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
                               r"(?:\.[wn])?\s+(?:r\d+|lr|sp|ip|fp|sl)\s*,\s*=\s*"
                               r"([+-]?(?:0x[0-9a-f]+|[0-9]+))\s*$", source))
    if wanted_lit:
        from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
        loaded = Counter()
        for i in Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(data, address):
            if re.fullmatch(r"ldr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?(?:\.w)?",
                            i.mnemonic) and '[pc' in i.op_str:
                m = re.search(r"\[pc(?:, #(-?0x[0-9a-f]+|-?[0-9]+))?\]", i.op_str)
                if not m:
                    continue
                off = int(m.group(1), 0) if m.group(1) else 0
                # Literal loads use Align(PC + 4, 4) as base
                # for both narrow and wide encodings.
                base = (i.address + 4) & ~3
                pos = base + off - address
                if 0 <= pos <= len(data) - 4:
                    loaded[int.from_bytes(data[pos:pos + 4], 'little')] += 1
        missing_lit = wanted_lit - loaded
        if missing_lit:
            raise ValueError(
                f"literal pool load mismatch at {address:#x}: "
                f"{[hex(v) for v in missing_lit]} not loaded "
                "(pool out of PC-relative range?)")
    # AUDIT477: ldr =label/=symbol/=expression with a
    # far pool likewise loads the wrong register/
    # offset; only numeric =value was verified above.
    # Re-assemble each such line with a sentinel pool
    # value and require some emitted ldr to actually
    # load the sentinel into the written register.
    for _m in re.finditer(
            r"(?im)^[ \t]*ldr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|"
            r"ge|lt|gt|le|al|hs|lo)?(?:\.[wn])?[ \t]+"
            r"(r\d+|lr|sp|ip|fp|sl)[ \t]*,[ \t]*=[ \t]*"
            r"([^\n]+?)[ \t]*$", source):
        if re.fullmatch(r"[+-]?(?:0x[0-9a-f]+|[0-9]+)",
                        _m.group(2), re.I):
            continue
        _sentinel = 0x5A17C0DE
        _variant = (source[:_m.start(2)] + hex(_sentinel)
                    + source[_m.end(2):])
        _vdata, _ = Ks(KS_ARCH_ARM,
                       KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN
                       ).asm(_variant, addr=address)
        _ok = False
        if _vdata is not None and len(_vdata) == len(data):
            from capstone import (Cs, CS_ARCH_ARM,
                                  CS_MODE_THUMB, CS_MODE_MCLASS)
            for _i in Cs(CS_ARCH_ARM,
                         CS_MODE_THUMB | CS_MODE_MCLASS
                         ).disasm(bytes(_vdata), address):
                if not re.fullmatch(
                        r"ldr(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|"
                        r"ge|lt|gt|le|al|hs|lo)?(?:\.w)?",
                        _i.mnemonic) or '[pc' not in _i.op_str:
                    continue
                _pm = re.search(
                    r"\[pc(?:, #(-?0x[0-9a-f]+|-?[0-9]+))?\]",
                    _i.op_str)
                if not _pm:
                    continue
                _off = int(_pm.group(1), 0) if _pm.group(1) else 0
                _pos = ((_i.address + 4) & ~3) + _off - address
                if 0 <= _pos <= len(_vdata) - 4 and \
                        int.from_bytes(
                            _vdata[_pos:_pos + 4],
                            'little') == _sentinel and \
                        {'ip': 'r12', 'fp': 'r11',
                         'sl': 'r10'}.get(
                            _i.op_str.split(',')[0].strip(),
                            _i.op_str.split(',')[0].strip()) == \
                        {'ip': 'r12', 'fp': 'r11',
                         'sl': 'r10'}.get(_m.group(1).lower(),
                                           _m.group(1).lower()):
                    _ok = True
                    break
        if not _ok:
            raise ValueError(
                f"literal pool load mismatch at {address:#x}: "
                f"={_m.group(2)} not loaded into "
                f"{_m.group(1)} (pool out of PC-relative "
                f"range?)")
    # AUDIT360: a duplicated register in a push/pop/ldm/stm
    # list is silently deduplicated by Keystone (stderr
    # warning only), changing the stack frame size versus
    # the written list. Reject duplicates; list order is
    # architecturally irrelevant and stays allowed.
    for m in re.finditer(r"\{([^{}]*)\}", source):
        regs = []
        _alias360 = {'sp': 13, 'lr': 14, 'pc': 15,
                     'ip': 12, 'fp': 11, 'sl': 10}
        for tok in m.group(1).split(','):
            tok = tok.strip().lower()
            rm = re.fullmatch(
                r"(r\d+|sp|lr|pc|ip|fp|sl)-"
                r"(r\d+|sp|lr|pc|ip|fp|sl)", tok)
            if rm:
                _lo = _alias360.get(rm.group(1)) or int(
                    rm.group(1)[1:])
                _hi = _alias360.get(rm.group(2)) or int(
                    rm.group(2)[1:])
                regs.extend(range(_lo, _hi + 1))
            elif re.fullmatch(r"r\d+|sp|lr|pc|ip|fp|sl", tok):
                regs.append(_alias360[tok] if tok in _alias360
                            else int(tok[1:]))
            elif re.fullmatch(r"[sd]\d+", tok):
                regs.append(tok)
            else:
                _sm = re.fullmatch(r"([sd])(\d+)-([sd])(\d+)",
                                   tok)
                if _sm and _sm.group(1) == _sm.group(3):
                    regs.extend(
                        f"{_sm.group(1)}{_n}" for _n in range(
                            int(_sm.group(2)),
                            int(_sm.group(4)) + 1))
        if len(regs) != len(set(regs)):
            raise ValueError(
                f"duplicated register in list {{{m.group(1)}}} "
                f"at {address:#x} (assembler deduplicates silently)")
    # AUDIT301 strict guard (HYPERORCUS_STRICT_CBZ=1):
    # Keystone silently truncates cbz/cbnz label offsets
    # beyond +126 (W280-W292 occupied, W290 guard). The
    # same-size unconditional 'b label' variant encodes
    # the intended target; any mismatch is truncation.
    # Env-gated so historical rebuilds stay byte-identical.
    import os
    if os.environ.get('HYPERORCUS_STRICT_CBZ') == '1':
        pat = re.compile(r'(?im)^(\s*)cb[n]?z(?:\.[wn])?\s+r\d+\s*,\s*\(?\s*(\.?[A-Za-z_][\w$.]*)\s*\)?\s*$')
        if pat.search(source):
            variant = pat.sub(r'\1b \2', source)
            vdata, _ = Ks(KS_ARCH_ARM,
                          KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN
                          ).asm(variant, addr=address)
            if vdata is not None and len(vdata) == len(data):
                from capstone import (Cs, CS_ARCH_ARM,
                                      CS_MODE_THUMB, CS_MODE_MCLASS)
                md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
                orig = {i.address: i for i in md.disasm(data, address)}
                for i in md.disasm(bytes(vdata), address):
                    o = orig.get(i.address)
                    if o is not None and o.mnemonic in ('cbz', 'cbnz') \
                            and i.mnemonic == 'b':
                        ot = int(o.op_str.split('#')[1], 16)
                        vt = int(i.op_str.split('#')[1], 16)
                        if ot != vt:
                            raise ValueError(
                                f"cbz/cbnz truncation at {i.address:#x}: "
                                f"encoded {ot:#x}, intended {vt:#x}")
    # AUDIT425: adr label beyond imm12 silently wraps
    # modulo 4096 (adr +6000 -> addw #1904; adr -4092
    # -> subw #0), and ldr/ldrb label beyond PC range
    # returns wrong register/offset bytes. Reject store
    # label forms and verify each adr/ldr label target
    # (and ldr register) by re-assembling with that
    # line as bl label, whose encoded target is exact.
    adr_lines = []
    for m in re.finditer(
            r"(?im)^[ \t]*(?:adr|ldr|ldrb|ldrh|ldrsb|ldrsh)"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
            r"(?:\.[wn])?\s+"
            r"(r\d+|lr|sp|pc|ip|fp|sl)\s*,\s*\(?\s*"
            r"(\.?[A-Za-z_][\w$.]*)\s*\)?[ \t]*$",
            source):
        adr_lines.append((m, m.group(1).lower(),
                          m.group(2)))
    for m in re.finditer(
            r"(?im)^[ \t]*(?:pld|pli)"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
            r"(?:\.[wn])?\s+\(?\s*"
            r"(\.?[A-Za-z_][\w$.]*)\s*\)?[ \t]*$",
            source):
        adr_lines.append((m, None, m.group(1)))
    for m in re.finditer(
            r"(?im)^[ \t]*vldr"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
            r"(?:\.[wn])?\s+(s\d+)\s*,\s*\(?\s*"
            r"(\.?[A-Za-z_][\w$.]*)\s*\)?[ \t]*$",
            source):
        adr_lines.append((m, m.group(1).lower(),
                          m.group(2)))
    for m in re.finditer(
            r"(?im)^[ \t]*ldrd"
            r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al|hs|lo)?"
            r"(?:\.[wn])?\s+"
            r"(r\d+|lr|sp|pc|ip|fp|sl)\s*,\s*"
            r"(?:r\d+|lr|sp|pc|ip|fp|sl)\s*,\s*\(?\s*"
            r"(\.?[A-Za-z_][\w$.]*)\s*\)?[ \t]*$",
            source):
        adr_lines.append((m, m.group(1).lower(),
                          m.group(2)))
    if adr_lines:
        from capstone import (Cs, CS_ARCH_ARM,
                              CS_MODE_THUMB, CS_MODE_MCLASS)
        md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
        orig = {i.address: i for i in md.disasm(data, address)}
        for m, reg, label in adr_lines:
            variant = (source[:m.start()] + f"bl {label}"
                       + source[m.end():])
            _it = None
            for _itm in re.finditer(
                    r"(?im)^[ \t]*it[te]{0,3}[ \t]+"
                    r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|"
                    r"gt|le|al|hs|lo)[ \t]*$",
                    variant[:m.start()]):
                _it = _itm
            if _it is not None and \
                    variant[_it.end():m.start()].count(
                        '\n') <= 4:
                variant = (variant[:_it.start()] + 'nop'
                           + variant[_it.end():])
            vdata, _ = Ks(KS_ARCH_ARM,
                          KS_MODE_THUMB | KS_MODE_LITTLE_ENDIAN
                          ).asm(variant, addr=address)
            if vdata is None:
                continue
            for vi in md.disasm(bytes(vdata), address):
                o = orig.get(vi.address)
                _omn = re.sub(
                    r"(?:eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|"
                    r"gt|le|al|hs|lo)(\.w)?$", r"\1",
                    o.mnemonic) if o is not None else ''
                if o is None or vi.mnemonic != 'bl' \
                        or _omn not in ('adr', 'addw',
                                        'subw', 'ldr',
                                        'ldr.w', 'ldrb',
                                        'ldrb.w', 'ldrh',
                                        'ldrh.w', 'ldrsb', 'ldrsb.w', 'ldrsh', 'ldrsh.w', 'pld', 'pli', 'vldr', 'ldrd', 'ldc', 'stc'):
                    continue
                intended = symbols.get(
                    label, int(vi.op_str[1:], 0))
                if len(vdata) != len(data):
                    # Narrow insn replaced by wide bl: a
                    # forward label shifts by the total
                    # length change (alignment padding
                    # before the label may absorb part).
                    definition = re.search(
                        r"(?m)^[ \t]*" + re.escape(label)
                        + r"[ \t]*:", source)
                    if definition and \
                            definition.start() > m.start():
                        intended -= len(vdata) - len(data)
                base = (o.address + 4) & ~3
                if _omn.startswith(('ldr', 'pld', 'pli',
                                     'vldr')):
                    pm = re.search(
                        r"\[pc(?:, #(-?0x[0-9a-f]+|-?[0-9]+))?\]",
                        o.op_str)
                    off = int(pm.group(1), 0) \
                        if pm and pm.group(1) else 0
                    encoded = base + off
                    got_reg = o.op_str.split(',')[0].strip()
                    _alias = {'ip': 'r12', 'fp': 'r11',
                              'sl': 'r10'}
                    if reg is not None and \
                            _alias.get(got_reg, got_reg) != \
                            _alias.get(reg, reg):
                        raise ValueError(
                            f"ldr label register mismatch at "
                            f"{o.address:#x}: encoded {got_reg}, "
                            f"written {reg}")
                else:
                    imm = int(o.op_str.rsplit('#', 1)[1], 0)
                    encoded = base - imm \
                        if _omn == 'subw' else base + imm
                if encoded != intended:
                    raise ValueError(
                        f"adr/ldr label truncation at "
                        f"{o.address:#x}: encoded "
                        f"{encoded:#x}, intended "
                        f"{intended:#x}")
                break
    return data


def literal_addresses(source):
    """Share immutable address constants within a generated Thumb helper."""
    import re
    source = source.splitlines() if isinstance(source, str) else list(source)
    result, index = [], 0
    while index < len(source):
        low = re.fullmatch(r'movw (\w+),#(\d+)', source[index])
        high = (re.fullmatch(r'movt (\w+),#(\d+)', source[index + 1])
                if index + 1 < len(source) else None)
        if low and high and low[1] == high[1]:
            result.append(f'ldr {low[1]},={int(low[2]) | int(high[2]) << 16:#x}')
            index += 2
        else:
            result.append(source[index])
            index += 1
    return result + ['.ltorg']


class Builder:
    def __init__(self, source=T.STOCK, *, target=T):
        self.target = target
        self.source = Path(source).resolve()
        self.image = Image(self.source)
        expected = Image(target.STOCK)
        if self.image.mem != expected.mem or self.image.entry != expected.entry:
            raise ValueError(f"input is not the supplied {getattr(target, 'NAME', 'LAMZU 00.00.01.16')} image")
        if self.image.base != target.BASE or len(self.image.data) != target.SPAN:
            raise ValueError("unexpected firmware address span")
        if self.image.u32(target.BASE) != target.SP or self.image.u32(target.BASE + 4) != target.RESET:
            raise ValueError("unexpected target vectors")
        self.changes = {}
        self.reasons = {}
        self.pools = []
        self.allocations = []
        self.symbols = {}

    def edit(self, address, data, reason):
        address = getattr(self, 'target', T).flash_source(address)
        for i, value in enumerate(bytes(data)):
            a = address + i
            if a not in self.image.mem:
                raise ValueError(f"cannot write unowned HEX gap {a:#x}")
            if a in self.changes and self.changes[a] != value:
                raise ValueError(f"conflicting edits at {a:#x}: {self.reasons[a]} / {reason}")
            if value != self.image.mem[a]:
                self.changes[a] = value
                self.reasons[a] = reason

    def add_pool(self, start, end):
        if any(not (end <= a or start >= b) for a, b in self.pools):
            raise ValueError("overlapping pools")
        self.pools.append((start, end))
        self.pools.sort()

    def alloc(self, name, data_bytes, alignment=2):
        if name in self.symbols:
            raise ValueError(f"duplicate symbol {name}")
        data_bytes = bytes(data_bytes)
        for i, (a, end) in enumerate(self.pools):
            start = (a + alignment - 1) & -alignment
            if start + len(data_bytes) <= end:
                self.edit(start, data_bytes, name)
                self.pools[i] = (start + len(data_bytes), end)
                self.symbols[name] = start
                self.allocations.append(dict(name=name, address=f"0x{start:08X}", bytes=len(data_bytes)))
                return start
        raise ValueError(f"no proven pool fits {name} ({len(data_bytes)} bytes)")

    def code(self, name, source):
        if name in self.symbols:
            raise ValueError(f"duplicate symbol {name}")
        if not isinstance(source, str):
            source = list(source)
        compact = literal_addresses(source)
        for i, (a, end) in enumerate(self.pools):
            a = (a + 1) & ~1
            data = assemble(source, a)
            compressed = assemble(compact, a)
            if len(compressed) < len(data):
                data = compressed
            if a + len(data) <= end:
                self.edit(a, data, name)
                self.pools[i] = (a + len(data), end)
                self.symbols[name] = a
                self.allocations.append(dict(name=name, address=f"0x{a:08X}", bytes=len(data)))
                return a
        raise ValueError(f"no proven code pool fits {name}")

    def bl(self, runtime_callsite, target, reason):
        old = self.image.get(getattr(self, 'target', T).flash_source(runtime_callsite), 4)
        from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
        ins = next(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(old, runtime_callsite), None)
        if ins is None or ins.mnemonic not in ("bl", "blx"):
            raise ValueError(f"not a call at {runtime_callsite:#x}")
        data = assemble(f"bl #{target:#x}", runtime_callsite)
        if len(data) != 4:
            raise ValueError("call size changed")
        decoded = next(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(data, runtime_callsite))
        if int(decoded.op_str.lstrip('#'), 0) != target & ~1:
            raise ValueError(f"Thumb BL target out of range: {runtime_callsite:#x}->{target:#x}")
        self.edit(runtime_callsite, data, reason)

    def branch(self, runtime_entry, target, reason):
        data = assemble(f"b.w #{target:#x}", runtime_entry)
        if len(data) != 4:
            raise ValueError("branch size changed")
        from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
        decoded = next(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(data, runtime_entry))
        if int(decoded.op_str.lstrip('#'), 0) != target & ~1:
            raise ValueError(f"Thumb B target out of range: {runtime_entry:#x}->{target:#x}")
        self.edit(runtime_entry, data, reason)

    def output_image(self):
        data = bytearray(self.image.data)
        for a, v in self.changes.items():
            data[a - self.image.base] = v
        return bytes(data)

    def write(self, destination):
        destination = Path(destination).resolve()
        target = getattr(self, 'target', T)
        protected = {self.source, T.STOCK.resolve(), target.STOCK.resolve()}
        protected.update(Path(p).resolve() for p in getattr(target, 'PROTECTED_SOURCES', ()))
        if destination in protected:
            raise ValueError("refusing to overwrite original firmware")
        lines, upper, touched = [], 0, set()
        for line in self.source.read_bytes().splitlines(keepends=True):
            body = line.rstrip(b"\r\n")
            term = line[len(body):]
            record = bytearray.fromhex(body[1:].decode("ascii"))
            n, lo, kind = record[0], int.from_bytes(record[1:3], "big"), record[3]
            if kind == 4:
                upper = int.from_bytes(record[4:-1], "big") << 16
            elif kind == 2:
                upper = int.from_bytes(record[4:-1], "big") << 4
            elif kind == 0:
                changed = False
                for i in range(n):
                    a = upper + lo + i
                    if a in self.changes:
                        record[4 + i] = self.changes[a]
                        touched.add(a)
                        changed = True
                if changed:
                    record[-1] = -sum(record[:-1]) & 255
                    rendered = record.hex()
                    if body == body.upper():
                        rendered = rendered.upper()
                    line = b":" + rendered.encode("ascii") + term
            lines.append(line)
        if touched != set(self.changes):
            raise ValueError("not all patches found in source data records")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(b"".join(lines))
        check = Image(destination)
        wanted = dict(self.image.mem)
        wanted.update(self.changes)
        if check.mem != wanted or check.entry != self.image.entry:
            raise AssertionError("written HEX differs from requested sparse edits")
        return destination

    def manifest(self, profile):
        target = getattr(self, 'target', T)
        return dict(target=getattr(target, 'NAME', 'LAMZU Thorn V2 00.00.01.16'), profile=profile,
                    source=str(self.source), base=hex(target.BASE), span=target.SPAN,
                    changed_bytes=len(self.changes), allocations=self.allocations,
                    symbols={k:hex(v) for k,v in self.symbols.items()},
                    edits=[dict(address=hex(a), old=self.image.mem[a], new=v,
                                reason=self.reasons[a]) for a,v in sorted(self.changes.items())])
