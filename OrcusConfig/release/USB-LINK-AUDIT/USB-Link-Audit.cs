// ORCUS / Crystal own-device one-shot USB link audit. Normal Windows account, read-only.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace OrcusLinkAudit
{
    sealed class AuditError : Exception { public AuditError(string reason) : base(reason) {} }
    sealed class Node {
        public string Instance, Parent, Hub;
        public uint Port;
        public long Arrival;
        public long? Removal;
        static bool Eq(string a,string b) { return String.Equals(a,b,StringComparison.OrdinalIgnoreCase); }
        public bool Same(Node n) {
            return n!=null && Eq(Instance,n.Instance) && Eq(Parent,n.Parent) && Eq(Hub,n.Hub) &&
                   Port==n.Port && Arrival==n.Arrival && Removal==n.Removal;
        }
        // Opaque comparison tag: never export raw PnP identifiers or times.
        public string Epoch(ushort pid,ushort addr) {
            var s=String.Join("|",new[] {pid.ToString("X4"),Instance.ToUpperInvariant(),Parent.ToUpperInvariant(),
                Hub.ToUpperInvariant(),Port.ToString(CultureInfo.InvariantCulture),Arrival.ToString(CultureInfo.InvariantCulture),
                Removal.HasValue ? Removal.Value.ToString(CultureInfo.InvariantCulture) : "no-removal-value",
                addr.ToString(CultureInfo.InvariantCulture)});
            using (var sha=SHA256.Create()) return Hex(sha.ComputeHash(Encoding.UTF8.GetBytes(s)));
        }
        public static string Hex(byte[] b) { return BitConverter.ToString(b).Replace("-","").ToLowerInvariant(); }
        public static void Validate(Node n,ushort pid) {
            if(n==null || String.IsNullOrEmpty(n.Parent) || String.IsNullOrEmpty(n.Hub) ||
               n.Instance==null || !n.Instance.StartsWith(Prefix(pid),StringComparison.OrdinalIgnoreCase))
                throw new AuditError("target-identity-incomplete");
            if(n.Port==0 || n.Port>255) throw new AuditError("invalid-port");
            if(n.Arrival<=0 || (n.Removal.HasValue && n.Removal.Value>=n.Arrival))
                throw new AuditError("arrival-unverified");
        }
        public static string Prefix(ushort pid) { return "USB\\VID_37B0&PID_"+pid.ToString("X4")+"\\"; }
    }

    sealed class Pipe {
        public byte[] Raw; public byte Endpoint, Interval;
        public int Packet, Transactions; public uint? NominalPeriod;
        public bool IsInterruptIn { get { return (Raw[2]&0x80)!=0 && (Raw[3]&3)==3; } }
        public string Descriptor { get { return Node.Hex(Raw); } }
    }
    sealed class Link {
        public ushort Address; public byte Speed, Config;
        public List<Pipe> Pipes = new List<Pipe>();
        public byte[] DeviceFields; // Numeric USB descriptor, no string-descriptor reads.
        public bool Same(Link l) {
            return Address==l.Address && Speed==l.Speed && Config==l.Config && DeviceFields.SequenceEqual(l.DeviceFields) &&
              Pipes.Select(x=>x.Descriptor).OrderBy(x=>x,StringComparer.Ordinal).SequenceEqual(l.Pipes.Select(x=>x.Descriptor).OrderBy(x=>x,StringComparer.Ordinal));
        }
        public string SpeedName { get { return Speed==2?"high":Speed==1?"full":"low"; } }
        public static Link Parse(byte[] b,int got,uint port,ushort pid) {
            // WDK 10.0.26100.0 usbioctl.h: packed 35B header, 11B USB_PIPE_INFO.
            if(b==null || got<35 || got>b.Length) throw new AuditError("short-hub-response");
            if(BitConverter.ToUInt32(b,0)!=port || BitConverter.ToUInt32(b,31)!=1)
                throw new AuditError("port-not-connected");
            if(b[4]!=18 || b[5]!=1 || BitConverter.ToUInt16(b,12)!=0x37b0 ||
               BitConverter.ToUInt16(b,14)!=pid || b[24]!=0)
                throw new AuditError("hub-device-mismatch");
            int usb=BitConverter.ToUInt16(b,6); // ONLY guard EX API's USB2-range semantics, not link speed.
            if(usb<0x100 || usb>=0x300 || b[23]>2) throw new AuditError("speed-not-supported-by-usb2-audit");
            ushort addr=BitConverter.ToUInt16(b,25);
            if(b[22]==0 || addr==0 || addr>127) throw new AuditError("not-configured");
            uint n=BitConverter.ToUInt32(b,27);
            if(n>32 || got<35+11*n) throw new AuditError("truncated-or-invalid-pipe-list");
            var link=new Link{Address=addr,Speed=b[23],Config=b[22],DeviceFields=b.Skip(4).Take(18).ToArray()};
            var used=new HashSet<byte>();
            for(int i=0;i<(int)n;i++) {
                int j=35+11*i; byte[] d=b.Skip(j).Take(7).ToArray();
                if(d[0]!=7 || d[1]!=5 || (d[2]&15)==0 || (d[2]&0x70)!=0 || !used.Add(d[2]))
                    throw new AuditError("invalid-or-duplicate-pipe");
                int w=BitConverter.ToUInt16(d,4);
                var p=new Pipe{Raw=d,Endpoint=d[2],Interval=d[6],Packet=w&2047,Transactions=1+((w>>11)&3)};
                // Only claim a service-period value for the known standard 1-interval case.
                // For other active endpoints retain descriptor and size; do not infer host schedule.
                if(p.IsInterruptIn) {
                    if(p.Packet==0 || p.Interval==0 || p.Transactions>3 || (w&0xe000)!=0 ||
                       (link.Speed!=2 && (p.Transactions!=1 || p.Packet>(link.Speed==1?64:8))) ||
                       (link.Speed==2 && (p.Packet>1024 || p.Interval>16)))
                        throw new AuditError("invalid-interrupt-in");
                    if(p.Interval==1 && link.Speed>0) p.NominalPeriod=(uint)(link.Speed==2?125:1000);
                }
                link.Pipes.Add(p);
            }
            return link;
        }
    }

    interface IReadOnly {
        Node[] Find(ushort pid);
        Link Read(Node n,ushort pid);
    }
    sealed class Result {
        public ushort Pid; public string Reason, Epoch, DescriptorSource, Classification;
        public Link Link;
        public bool Confirmed { get { return Link!=null; } }
        // Output only controlled labels, numbers, a hash, and numeric endpoint descriptors.
        public string Json() {
            string head="{\"vidpid\":\"37B0:"+Pid.ToString("X4")+"\"";
            if(!Confirmed) return head+",\"status\":\"unknown\",\"reason\":\""+Reason+"\"}";
            string pipes=String.Join(",",Link.Pipes.Where(p=>p.IsInterruptIn).Select(p=>
              "{\"address\":\"0x"+p.Endpoint.ToString("X2")+"\",\"max_packet\":"+p.Packet+
              ",\"transactions_per_service\":"+p.Transactions+",\"bInterval\":"+p.Interval+
              ",\"declared_nominal_period_us\":"+(p.NominalPeriod.HasValue?p.NominalPeriod.Value.ToString(CultureInfo.InvariantCulture):"null")+
              ",\"endpoint_descriptor\":\""+p.Descriptor+"\"}"));
            string desc=(DescriptorSource=="matched-w134-mouse-endpoint-template"?",\"endpoint_descriptor\":\"07058103080001\"":"");
            return head+",\"status\":\"paired-active-link-snapshots\",\"speed_source\":\"negotiated-active-link\",\"speed\":\""+Link.SpeedName+
              "\",\"connection_epoch\":\""+Epoch+"\",\"descriptor_source\":\""+DescriptorSource+"\""+
              desc+",\"classification\":\""+Classification+"\",\"configuration\":"+Link.Config+",\"interrupt_in\":["+pipes+"]}";
        }
    }
    static class Audit {
        static Node Single(IReadOnly io,ushort pid) {
            var nodes=io.Find(pid);
            if(nodes.Length==0) throw new AuditError("absent");
            if(nodes.Length!=1) throw new AuditError("ambiguous-target-count");
            Node.Validate(nodes[0],pid);return nodes[0];
        }
        public static Result Run(IReadOnly io,ushort pid) {
            if(pid!=0x42 && pid!=0x36) throw new AuditError("unsupported-target");
            var r=new Result{Pid=pid};
            try {
                Node first=Single(io,pid);
                Link a=io.Read(first,pid);
                Node mid=Single(io,pid);
                if(!first.Same(mid)) throw new AuditError("connection-changed");
                Link b=io.Read(mid,pid);
                Node last=Single(io,pid);
                if(!first.Same(last) || !a.Same(b)) throw new AuditError("connection-or-pipes-changed");
                r.Epoch=first.Epoch(pid,a.Address);r.Link=a;
                // Active pipe identity beyond the descriptor is not supplied by EX.
                // Match just the known mouse template, require unique 8B interrupt IN.
                bool match=pid==0x42 && a.Config==1 &&
                  a.Pipes.Count(p=>p.IsInterruptIn && p.Packet==8)==1 &&
                  a.Pipes.Count(p=>p.Descriptor=="07058103080001")==1;
                r.DescriptorSource=match?"matched-w134-mouse-endpoint-template":"active-hub-open-pipe-list";
                r.Classification=a.Speed!=2?"not-high-speed":match?"hs-and-mouse-template-match":
                    pid==0x36?"hs-link-only-receiver-interface-unverified":"hs-link-only-mouse-interface-unverified";
                return r;
            } catch(AuditError e) {r.Link=null;r.Reason=e.Message;return r;}
            catch(Exception) {r.Link=null;r.Reason="windows-read-unavailable";return r;}
        }
    }

    sealed class WindowsReadOnly : IReadOnly {
        const uint FILTER_ENUMERATOR_PRESENT=0x101;
        // Only Windows SDK's documented read-only APIs. No interface reset, write, report exchange,
        // PnP enable/disable, driver installation, process spawning, or elevation.
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_Device_ID_List_SizeW(out uint n,string filter,uint flags);
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_Device_ID_ListW(string filter,[Out]char[] list,uint n,uint flags);
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Locate_DevNodeW(out uint dev,string instance,uint flags);
        [DllImport("cfgmgr32.dll",ExactSpelling=true)]
        static extern uint CM_Get_Parent(out uint parent,uint dev,uint flags);
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_Device_IDW(uint dev,[Out]char[] buffer,uint n,uint flags);
        [StructLayout(LayoutKind.Sequential)] struct Key { public Guid guid;public uint index; public Key(string g,uint i){guid=new Guid(g);index=i;} }
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_DevNode_PropertyW(uint dev,ref Key k,out uint type,[Out]byte[] buffer,ref uint size,uint flags);
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_Device_Interface_List_SizeW(out uint n,ref Guid iface,string instance,uint flags);
        [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern uint CM_Get_Device_Interface_ListW(ref Guid iface,string instance,[Out]char[] list,uint n,uint flags);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true,ExactSpelling=true)]
        static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr sa,uint disposition,uint flags,IntPtr template);
        [DllImport("kernel32.dll",SetLastError=true,ExactSpelling=true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        static extern bool DeviceIoControl(SafeFileHandle h,uint code,byte[] input,uint n,[Out]byte[] output,uint cap,out uint count,IntPtr ov);
        static Key PortKey=new Key("a45c254e-df1c-4efd-8020-67d146a850e0",30);
        static Key ArrivalKey=new Key("83da6326-97a6-4088-9453-a1923f573b29",102);
        static Key RemovalKey=new Key("83da6326-97a6-4088-9453-a1923f573b29",103);
        static void Check(uint rc,string reason) {if(rc!=0) throw new AuditError(reason);}
        static string[] Multi(char[] b) {
            if(b.Length==0 || b[b.Length-1]!='\0') throw new AuditError("unterminated-device-list");
            return new string(b).Split(new[]{'\0'},StringSplitOptions.RemoveEmptyEntries);
        }
        static byte[] Property(uint node,Key key,uint expected,uint n,string why,bool optional) {
            byte[] b=new byte[n];uint type,size=n;
            uint rc=CM_Get_DevNode_PropertyW(node,ref key,out type,b,ref size,0);
            // CR_NO_SUCH_VALUE only: a device with no prior recorded removal may be valid.
            if(optional && rc==0x25) return null;
            Check(rc,why);
            if(type!=expected || size!=n) throw new AuditError(why);
            return b;
        }
        static string[] Interfaces(string parent) {
            Guid hub=new Guid("f18a0e88-c30c-11d0-8815-00a0c906bed8");
            uint n;Check(CM_Get_Device_Interface_List_SizeW(out n,ref hub,parent,0),"hub-interface-unavailable");
            if(n==0 || n>16384) throw new AuditError("invalid-hub-interface-list");
            char[] b=new char[n];Check(CM_Get_Device_Interface_ListW(ref hub,parent,b,n,0),"hub-interface-changed");
            return Multi(b);
        }
        public Node[] Find(ushort pid) {
            string filter=Node.Prefix(pid).TrimEnd('\\');uint n;
            Check(CM_Get_Device_ID_List_SizeW(out n,filter,FILTER_ENUMERATOR_PRESENT),"pnp-list-unavailable");
            if(n==0 || n>16384) throw new AuditError("invalid-target-list");
            char[] list=new char[n];Check(CM_Get_Device_ID_ListW(filter,list,n,FILTER_ENUMERATOR_PRESENT),"pnp-list-changed");
            // Exact target-ID prefix without &MI_xx. Never query other devices.
            string[] ids=Multi(list).Where(s=>s.StartsWith(Node.Prefix(pid),StringComparison.OrdinalIgnoreCase)).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
            if(ids.Length!=1) return new Node[ids.Length];
            uint dev,par;
            Check(CM_Locate_DevNodeW(out dev,ids[0],0),"target-disappeared");
            Check(CM_Get_Parent(out par,dev,0),"parent-unavailable");
            char[] b=new char[200];
            Check(CM_Get_Device_IDW(par,b,(uint)b.Length,0),"hub-id-unavailable");
            string parent=new string(b).Split('\0')[0];
            if(String.IsNullOrEmpty(parent)) throw new AuditError("hub-id-unavailable");
            var hubs=Interfaces(parent);
            if(hubs.Length!=1) throw new AuditError("hub-interface-absent-or-ambiguous");
            uint port=BitConverter.ToUInt32(Property(dev,PortKey,7,4,"port-property-unavailable",false),0);
            long arrival=BitConverter.ToInt64(Property(dev,ArrivalKey,0x10,8,"arrival-time-unavailable",false),0);
            byte[] rem=Property(dev,RemovalKey,0x10,8,"removal-time-unavailable",true);
            var result=new Node{Instance=ids[0],Parent=parent,Hub=hubs[0],Port=port,Arrival=arrival,Removal=rem==null?(long?)null:BitConverter.ToInt64(rem,0)};
            Node.Validate(result,pid);return new[]{result};
        }
        public Link Read(Node n,ushort pid) {
            Node.Validate(n,pid);
            // Zero desired access (FILE_ANY_ACCESS documented read-only request), shared handle.
            // If access is refused, no stronger access, elevation or fallback is attempted.
            using(var h=CreateFileW(n.Hub,0,3,IntPtr.Zero,3,0,IntPtr.Zero)){
                if(h.IsInvalid) throw new AuditError("hub-handle-unavailable-with-normal-access");
                byte[] input=new byte[35+32*11],output=new byte[input.Length];
                Array.Copy(BitConverter.GetBytes(n.Port),input,4);
                uint got;
                // CTL_CODE(FILE_DEVICE_USB=0x22, USB_GET_NODE_CONNECTION_INFORMATION_EX=274,
                // METHOD_BUFFERED=0, FILE_ANY_ACCESS=0) from WDK.
                if(!DeviceIoControl(h,0x220448,input,(uint)input.Length,output,(uint)output.Length,out got,IntPtr.Zero))
                    throw new AuditError("read-only-hub-query-unavailable");
                if(got>output.Length) throw new AuditError("invalid-hub-size");
                return Link.Parse(output,(int)got,n.Port,pid);
            }
        }
    }

    // Offline, mock transport. --self-test never constructs WindowsReadOnly.
    sealed class Mock : IReadOnly {
        public Queue<Node[]> Nodes=new Queue<Node[]>(); public Queue<byte[]> Bytes=new Queue<byte[]>();
        public int Reads;
        public Node[] Find(ushort p) {return Nodes.Dequeue();}
        public Link Read(Node n,ushort p) {Reads++;byte[] b=Bytes.Dequeue();return Link.Parse(b,b.Length,n.Port,p);}
    }
    static class SelfTests {
        static int passed;
        static Node N(ushort pid=0x42,long arrival=5,uint port=7,string hub="fake-hub",string suffix="A",long? removal=null) {
            return new Node{Instance=Node.Prefix(pid)+suffix,Parent="fake-parent",Hub=hub,Port=port,Arrival=arrival,Removal=removal};
        }
        static byte[] B(ushort pid=0x42,byte speed=2,ushort packet=8,byte endpoint=0x81,byte interval=1,
                        ushort address=9,byte config=1,uint status=1,ushort bcd=0x200,uint port=7) {
            var b=new byte[46];Array.Copy(BitConverter.GetBytes(port),b,4);b[4]=18;b[5]=1;
            Array.Copy(BitConverter.GetBytes(bcd),0,b,6,2);Array.Copy(BitConverter.GetBytes((ushort)0x37b0),0,b,12,2);
            Array.Copy(BitConverter.GetBytes(pid),0,b,14,2);b[22]=config;b[23]=speed;
            Array.Copy(BitConverter.GetBytes(address),0,b,25,2);Array.Copy(BitConverter.GetBytes((uint)1),0,b,27,4);
            Array.Copy(BitConverter.GetBytes(status),0,b,31,4);
            b[35]=7;b[36]=5;b[37]=endpoint;b[38]=3;Array.Copy(BitConverter.GetBytes(packet),0,b,39,2);b[41]=interval;
            return b;
        }
        static Mock M(ushort pid=0x42,byte[] x=null,byte[] y=null) {
            var m=new Mock();for(int i=0;i<3;i++) m.Nodes.Enqueue(new[]{N(pid)});
            m.Bytes.Enqueue(x??B(pid));m.Bytes.Enqueue(y??x??B(pid));return m;
        }
        static Result Do(string name,Mock m,string expect,ushort pid=0x42,int? reads=null) {
            var r=Audit.Run(m,pid);
            if((r.Confirmed?r.Classification:r.Reason)!=expect || (reads.HasValue&&reads!=m.Reads))
                throw new Exception("FAIL "+name+" => "+r.Json());
            if(!r.Confirmed && (r.Json().Contains("connection_epoch")||r.Json().Contains("negotiated-active-link")))
                throw new Exception("FAIL partial success "+name);
            passed++;Console.WriteLine("PASS "+name);return r;
        }
        public static void Run() {
            var a=Do("HS active mouse template",M(),"hs-and-mouse-template-match",reads:2);
            if(a.Link.Pipes[0].NominalPeriod!=125)throw new Exception("HS units");
            var b=Do("FS with identical descriptor and bcdUSB",M(x:B(speed:1)),"not-high-speed");
            if(b.Link.Pipes[0].NominalPeriod!=1000)throw new Exception("FS units");
            Do("receiver HS; no wireless latency inference",M(0x36),"hs-link-only-receiver-interface-unverified",0x36);
            Do("different packet",M(x:B(packet:64)),"hs-link-only-mouse-interface-unverified");
            Do("different endpoint",M(x:B(endpoint:0x83)),"hs-link-only-mouse-interface-unverified");
            Do("different interval",M(x:B(interval:2)),"hs-link-only-mouse-interface-unverified");
            var m=M();m.Nodes.Clear();m.Nodes.Enqueue(new Node[0]);Do("absent",m,"absent",reads:0);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N(),N(suffix:"B")});Do("ambiguous",m,"ambiguous-target-count",reads:0);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new Node[0]);Do("unplug after first read",m,"absent",reads:1);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new[]{N(arrival:6)});
            Do("same ID unplug/replug after first read",m,"connection-changed",reads:1);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new[]{N(removal:4)});
            Do("late removal-history change",m,"connection-or-pipes-changed",reads:2);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new[]{N(hub:"other-hub")});
            Do("parent interface changed",m,"connection-changed",reads:1);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N()});m.Nodes.Enqueue(new[]{N(port:8)});
            Do("port changed",m,"connection-changed",reads:1);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N(arrival:0)});Do("arrival missing",m,"arrival-unverified",reads:0);
            m=M();m.Nodes.Clear();m.Nodes.Enqueue(new[]{N(removal:6)});Do("removal newer than arrival",m,"arrival-unverified",reads:0);
            Do("USB address changed",M(y:B(address:10)),"connection-or-pipes-changed");
            Do("speed changed",M(y:B(speed:1)),"connection-or-pipes-changed");
            Do("pipe changed",M(y:B(packet:16)),"connection-or-pipes-changed");
            Do("other PID on same port",M(x:B(pid:0x36)),"hub-device-mismatch");
            Do("port mismatch",M(x:B(port:6)),"port-not-connected");
            Do("disconnected status",M(x:B(status:0)),"port-not-connected");
            Do("not configured",M(x:B(config:0)),"not-configured");
            Do("unassigned address",M(x:B(address:0)),"not-configured");
            Do("USB3 ambiguous in EX",M(x:B(bcd:0x300)),"speed-not-supported-by-usb2-audit");
            Do("unknown speed code",M(x:B(speed:7)),"speed-not-supported-by-usb2-audit");
            Do("truncated",M(x:new byte[3]),"short-hub-response");
            var p=B();Array.Copy(BitConverter.GetBytes((uint)2),0,p,27,4);Do("truncated pipes",M(x:p),"truncated-or-invalid-pipe-list");
            p=B();p[35]=0;Do("bad pipe descriptor",M(x:p),"invalid-or-duplicate-pipe");
            Do("invalid HS interval",M(x:B(interval:17)),"invalid-interrupt-in");
            Do("invalid FS packet",M(x:B(speed:1,packet:65)),"invalid-interrupt-in");
            m=M();m.Nodes.Clear();for(int i=0;i<3;i++)m.Nodes.Enqueue(new[]{N(arrival:8)});
            var newConnection=Do("new connection opaque tag",m,"hs-and-mouse-template-match");
            if(a.Epoch==newConnection.Epoch)throw new Exception("epoch collision");
            if(a.Json().Contains("fake-")||a.Json().Contains("VID_37B0"))throw new Exception("privacy");
            // Reuse identical mock identity in a separate invocation must yield the same comparison tag.
            var equal=Do("stable connection opaque tag",M(),"hs-and-mouse-template-match");
            if(a.Epoch!=equal.Epoch)throw new Exception("unstable token");
            Console.WriteLine("PASS "+passed+" simulated cases; zero Windows/device calls");
        }
    }
    static class Program {
        public static int Main(string[] args) {
            if(args.Length==1 && args[0]=="--self-test"){try{SelfTests.Run();return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 2;}}
            if(args.Length==1 && args[0]=="--read"){var io=new WindowsReadOnly();var a=Audit.Run(io,0x42);var b=Audit.Run(io,0x36);
                Console.WriteLine("["+a.Json()+","+b.Json()+"]");return (a.Confirmed||b.Confirmed)?0:3;}
            Console.WriteLine("USB-Link-Audit --self-test   (offline, no hardware)\nUSB-Link-Audit --read        (one-shot, read-only ORCUS/Crystal; no elevation)");
            return args.Length==0?0:1;
        }
    }
}
