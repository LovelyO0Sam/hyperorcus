using System;
namespace OrcusConfig {
    internal partial class Orcus {
        public byte[] W16Control(int operation) {
            if (operation < 0) return Command(0x51, 18);
            if (operation > 1) throw new ArgumentException("Expected 0 or 1");
            return Command(0x51, 18, (byte)operation);
        }
    }
    internal static class W16LabConsole {
        static int Main(string[] args) {
            if (args.Length != 1 || (args[0]!="status" && args[0]!="enable" && args[0]!="disable")) {
                Console.WriteLine("ORCUS wired W16 experimental control: status | enable | disable");
                Console.WriteLine("Connect the ORCUS mouse directly by USB, select 8000 Hz. Enable is session-only. Never use on the receiver.");
                return args.Length==1 && args[0]=="--help" ? 0 : 2;
            }
            try {
                int op = args[0]=="enable" ? 1 : args[0]=="disable" ? 0 : -1;
                using (var mouse = new Orcus(false)) {
                    byte[] p=mouse.W16Control(op);
                    if(p.Length!=18 || p[0]!=0 || p[1]!=0x51) throw new InvalidOperationException("Unexpected W16 response");
                    Console.WriteLine("active={0} request={1} queued={2} fault={3} snapshot={4} compare_owned={5} timebase={6} status={7}",p[2],p[3],p[4],p[5],p[6],p[7],p[8],p[9]);
                    Console.WriteLine("cycles={0} exits={1}",BitConverter.ToUInt32(p,10),BitConverter.ToUInt32(p,14));
                    Console.WriteLine("Status 0=idle, 1=pending enable, 2=restoring, 3=prepared/active, 4=lockout. Active alone does not establish physical sensor lock.");
                    if (op>=0) Console.WriteLine("Request accepted; run status again after the worker processes it.");
                }
                return 0;
            } catch(Exception e) { Console.Error.WriteLine(e.Message); return 1; }
        }
    }
}
