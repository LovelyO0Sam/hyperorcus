// List disassembled instructions that are not contained in any function.
//@category ORCUS
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Listing;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

public class ListUnassigned extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Path out = Paths.get(args.length > 0 ? args[0] : "unassigned-clusters.tsv");
        Listing listing = currentProgram.getListing();
        FunctionManager fm = currentProgram.getFunctionManager();
        List<Instruction> unassigned = new ArrayList<>();
        InstructionIterator it = listing.getInstructions(true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            if (fm.getFunctionContaining(ins.getAddress()) == null) {
                unassigned.add(ins);
            }
        }
        List<List<Instruction>> clusters = new ArrayList<>();
        List<Instruction> current = new ArrayList<>();
        for (Instruction ins : unassigned) {
            if (!current.isEmpty()) {
                Instruction previous = current.get(current.size() - 1);
                long expected = previous.getAddress().getOffset() + previous.getLength();
                if (ins.getAddress().getOffset() != expected) {
                    clusters.add(current);
                    current = new ArrayList<>();
                }
            }
            current.add(ins);
        }
        if (!current.isEmpty()) clusters.add(current);

        try (BufferedWriter w = Files.newBufferedWriter(out, StandardCharsets.UTF_8)) {
            w.write("cluster\tstart\tend_exclusive\tinstructions\tfirst_mnemonic\tsecond_mnemonic\tpreceding_instruction\n");
            int index = 0;
            for (List<Instruction> cluster : clusters) {
                Instruction first = cluster.get(0);
                Instruction second = cluster.size() > 1 ? cluster.get(1) : null;
                Instruction prev = listing.getInstructionBefore(first.getAddress());
                w.write(String.format(
                    "%d\t0x%x\t0x%x\t%d\t%s\t%s\t%s%n",
                    index++,
                    first.getAddress().getOffset(),
                    cluster.get(cluster.size() - 1).getAddress().getOffset()
                        + cluster.get(cluster.size() - 1).getLength(),
                    cluster.size(),
                    first.getMnemonicString(),
                    second == null ? "" : second.getMnemonicString(),
                    prev == null ? "" : prev.getAddress() + ":" + prev.getMnemonicString()
                ));
            }
        }
        println("ListUnassigned instructions=" + unassigned.size() + " clusters=" + clusters.size());
    }
}
