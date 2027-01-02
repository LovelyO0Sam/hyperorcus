// Export Ghidra function inventory and decompiler output for a whole image.
//@category ORCUS
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.address.AddressSetView;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.FunctionManager;

import java.io.BufferedWriter;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class ExportDecompiled extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) {
            println("usage: ExportDecompiled.java <output-directory>");
            return;
        }
        Path out = Paths.get(args[0]);
        Path codeDir = out.resolve("functions");
        Files.createDirectories(codeDir);
        List<Function> functions = new ArrayList<>();
        FunctionManager fm = currentProgram.getFunctionManager();
        FunctionIterator it = fm.getFunctions(true);
        while (it.hasNext()) {
            functions.add(it.next());
        }
        functions.sort(Comparator.comparing(f -> f.getEntryPoint()));

        DecompInterface decomp = new DecompInterface();
        decomp.toggleCCode(true);
        decomp.toggleSyntaxTree(true);
        decomp.setSimplificationStyle("decompile");
        if (!decomp.openProgram(currentProgram)) {
            println("decompiler openProgram failed: " + decomp.getLastMessage());
        }

        Path tsv = out.resolve("functions.tsv");
        int ok = 0;
        int failed = 0;
        try (BufferedWriter w = Files.newBufferedWriter(tsv, StandardCharsets.UTF_8)) {
            w.write("entry\tname\tbody_bytes\tbody_ranges\tthunk\texternal\tdecompile_ok\tmessage\tcode_file\n");
            for (Function f : functions) {
                monitor.checkCancelled();
                Address entry = f.getEntryPoint();
                AddressSetView body = f.getBody();
                StringBuilder ranges = new StringBuilder();
                if (body != null) {
                    boolean first = true;
                    for (AddressRange range : body.getAddressRanges()) {
                        if (!first) ranges.append(";");
                        first = false;
                        ranges.append(String.format("0x%x-0x%x",
                            range.getMinAddress().getOffset(),
                            range.getMaxAddress().getOffset() + 1));
                    }
                }
                boolean external = f.isExternal();
                boolean thunk = f.isThunk();
                long bodyBytes = body == null ? 0 : body.getNumAddresses();
                String message = "";
                boolean success = false;
                String codeFile = "";
                if (!external) {
                    try {
                        DecompileResults result = decomp.decompileFunction(f, 120, monitor);
                        if (result != null && result.decompileCompleted()) {
                            if (result.getDecompiledFunction() != null) {
                                String c = result.getDecompiledFunction().getC();
                                String filename = String.format("0x%08x.c", entry.getOffset());
                                Path target = codeDir.resolve(filename);
                                Files.writeString(target, c, StandardCharsets.UTF_8);
                                codeFile = "functions/" + filename;
                                success = true;
                                ok++;
                            } else {
                                message = "decompiled function object is null";
                                failed++;
                            }
                        } else {
                            message = result == null
                                ? "decompile result is null"
                                : result.getErrorMessage();
                            failed++;
                        }
                    } catch (Exception e) {
                        message = e.toString();
                        failed++;
                    }
                }
                w.write(String.format(
                    "0x%08x\t%s\t%d\t%s\t%s\t%s\t%s\t%s\t%s%n",
                    entry.getOffset(),
                    f.getName().replace('\t', ' ').replace('\n', ' '),
                    bodyBytes,
                    ranges.toString(),
                    thunk,
                    external,
                    success,
                    (message == null ? "" : message).replace('\t', ' ').replace('\n', ' '),
                    codeFile
                ));
            }
        }
        decomp.dispose();
        println("ExportDecompiled functions=" + functions.size()
            + " ok=" + ok + " failed=" + failed
            + " project=" + currentProgram.getName());
    }
}
