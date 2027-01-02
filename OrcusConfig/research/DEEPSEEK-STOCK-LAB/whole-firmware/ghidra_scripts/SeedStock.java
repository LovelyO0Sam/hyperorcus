// Seed a raw ORCUS/Crystal image with its documented SRAM boot copies and
// known entry-point candidates before Ghidra's auto-analysis runs.
//@category ORCUS
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.mem.MemoryBlock;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;

public class SeedStock extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) {
            println("usage: SeedStock.java <seeds.csv> [copy-spec.csv]");
            return;
        }
        Memory memory = currentProgram.getMemory();
        if (args.length >= 2 && !args[1].trim().isEmpty()) {
            createBootCopies(memory, Paths.get(args[1]));
        }

        int created = 0;
        int skipped = 0;
        int failed = 0;
        FunctionManager fm = currentProgram.getFunctionManager();
        List<String> lines = Files.readAllLines(Paths.get(args[0]));
        for (String raw : lines) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] parts = line.split(",", 2);
            long value = Long.decode(parts[0].trim()).longValue();
            // A Thumb function pointer has bit 0 set; Ghidra code addresses
            // use the even instruction address and a TMode context.
            Address address = toAddr(value & ~1L);
            if (!memory.contains(address)) {
                skipped++;
                continue;
            }
            if (fm.getFunctionAt(address) != null || fm.getFunctionContaining(address) != null) {
                skipped++;
                continue;
            }
            try {
                Function function = createFunction(address, null);
                if (function != null) {
                    created++;
                    currentProgram.getSymbolTable().addExternalEntryPoint(address);
                } else {
                    failed++;
                }
            } catch (Exception e) {
                failed++;
                println("seed failed " + address + ": " + e.getMessage());
            }
        }
        println("SeedStock created=" + created + " skipped=" + skipped + " failed=" + failed);
    }

    private void createBootCopies(Memory memory, Path copySpec) throws Exception {
        for (String raw : Files.readAllLines(copySpec)) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] p = line.split(",");
            long source = Long.decode(p[0].trim()).longValue();
            long destination = Long.decode(p[1].trim()).longValue();
            int size = Integer.decode(p[2].trim()).intValue();
            byte[] data = new byte[size];
            memory.getBytes(toAddr(source), data);
            Address dest = toAddr(destination);
            if (memory.contains(dest)) {
                println("boot copy target already mapped: " + dest);
                continue;
            }
            String name = String.format("BOOTCOPY_%08x", destination);
            MemoryBlock block = memory.createInitializedBlock(
                name, dest, size, (byte) 0, monitor, false
            );
            block.setRead(true);
            block.setWrite(false);
            block.setExecute(true);
            memory.setBytes(dest, data);
            println("created boot-copy block " + name + " from " + String.format("%08x", source));
        }
    }
}
