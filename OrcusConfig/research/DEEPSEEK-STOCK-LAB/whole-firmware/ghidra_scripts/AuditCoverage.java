// Audit code coverage and unresolved code references after auto-analysis.
//@category ORCUS
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.address.AddressSetView;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.DataIterator;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;
import ghidra.program.model.symbol.ReferenceManager;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashSet;
import java.util.Set;

public class AuditCoverage extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Path out = Paths.get(args.length > 0 ? args[0] : ".");
        Files.createDirectories(out);
        Memory memory = currentProgram.getMemory();
        Listing listing = currentProgram.getListing();
        FunctionManager fm = currentProgram.getFunctionManager();

        AddressSet functionBodies = new AddressSet();
        int functionCount = 0;
        FunctionIterator functions = fm.getFunctions(true);
        while (functions.hasNext()) {
            Function f = functions.next();
            functionCount++;
            if (f.getBody() != null) {
                functionBodies.add(f.getBody());
            }
        }

        long instructionBytes = 0;
        long instructionsOutside = 0;
        long instructionCount = 0;
        Set<String> missingReferenceKeys = new HashSet<>();
        try (BufferedWriter w = Files.newBufferedWriter(
            out.resolve("unresolved-code-references.tsv"), StandardCharsets.UTF_8)) {
            w.write("from\tto\ttype\tflow\n");
            InstructionIterator instructions = listing.getInstructions(true);
            while (instructions.hasNext()) {
                monitor.checkCancelled();
                Instruction ins = instructions.next();
                Address from = ins.getAddress();
                instructionCount++;
                instructionBytes += ins.getLength();
                if (fm.getFunctionContaining(from) == null) {
                    instructionsOutside += ins.getLength();
                }
                Reference[] refs = ins.getReferencesFrom();
                for (Reference ref : refs) {
                    Address to = ref.getToAddress();
                    if (to == null || !memory.contains(to)) continue;
                    if (!ref.getReferenceType().isCall() && !ref.getReferenceType().isJump()) continue;
                    if (fm.getFunctionContaining(to) != null || fm.getFunctionAt(to) != null) continue;
                    MemoryBlock targetBlock = memory.getBlock(to);
                    if (targetBlock == null || !targetBlock.isExecute()) continue;
                    String key = from + "\t" + to + "\t" + ref.getReferenceType().getName();
                    if (missingReferenceKeys.add(key)) {
                        w.write(String.format("0x%x\t0x%x\t%s\t%s%n",
                            from.getOffset(), to.getOffset(),
                            ref.getReferenceType().getName(), ins.getFlowType().getName()));
                    }
                }
            }
        }

        long dataBytes = 0;
        DataIterator data = listing.getDefinedData(true);
        while (data.hasNext()) {
            data.next();
        }
        // Count bytes by unit type using address sets: initialized blocks that are
        // not code or addressed data are reported as "other".
        try (BufferedWriter w = Files.newBufferedWriter(
            out.resolve("coverage-by-block.tsv"), StandardCharsets.UTF_8)) {
            w.write("block\tstart\tend\tsize\tfunction_body_bytes\tinstruction_bytes\tother_bytes\n");
            for (MemoryBlock block : memory.getBlocks()) {
                AddressSet blockSet = new AddressSet(block.getStart(), block.getEnd());
                long inFunc = blockSet.intersect(functionBodies).getNumAddresses();
                long blockInstr = 0;
                InstructionIterator bi = listing.getInstructions(block.getStart(), true);
                while (bi.hasNext()) {
                    Instruction ins = bi.next();
                    if (!blockSet.contains(ins.getAddress())) break;
                    blockInstr += ins.getLength();
                }
                w.write(String.format(
                    "%s\t0x%x\t0x%x\t%d\t%d\t%d\t%d%n",
                    block.getName(), block.getStart().getOffset(),
                    block.getEnd().getOffset() + 1, block.getSize(),
                    inFunc, blockInstr, block.getSize() - Math.max(inFunc, blockInstr)
                ));
            }
        }

        StringBuilder summary = new StringBuilder();
        summary.append("program\t").append(currentProgram.getName()).append("\n");
        summary.append("functions\t").append(functionCount).append("\n");
        summary.append("instructions\t").append(instructionCount).append("\n");
        summary.append("instruction_bytes\t").append(instructionBytes).append("\n");
        summary.append("instruction_bytes_outside_functions\t").append(instructionsOutside).append("\n");
        summary.append("function_body_bytes\t").append(functionBodies.getNumAddresses()).append("\n");
        summary.append("unresolved_code_references\t").append(missingReferenceKeys.size()).append("\n");
        Files.writeString(out.resolve("coverage-summary.txt"), summary.toString(), StandardCharsets.UTF_8);
        println(summary.toString().replace('\n', ' '));
    }
}
