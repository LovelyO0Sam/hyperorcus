using System;
using System.Collections.Generic;
using System.IO;
using System.Threading;

namespace OrcusH20Config {
    // Receiver-local MI_02 only. Never use the mouse relay or a wired mouse handle.
    sealed class RadioPair {
        public byte[] Saved, Active, Anchors;
        public byte Origin;
        public string Path;
        static int serial = Environment.TickCount;

        public static bool Equal(byte[] a, byte[] b) {
            if (a == null || b == null || a.Length != b.Length) return false;
            for (int i=0; i<a.Length; ++i) if (a[i]!=b[i]) return false;
            return true;
        }

        public static int Mode(byte[] slots) {
            if (slots == null || slots.Length != 5) throw new InvalidDataException("频表长度错误");
            int count = new HashSet<byte>(slots).Count;
            if (count == 1 && slots[0] == 0) return 0;
            foreach (int c in slots)
                if (c < 3 || c > 80) throw new InvalidDataException("频点范围为 2403–2480 MHz");
            if (count != 1 && count != 5) throw new InvalidDataException("五频模式需要五个不同的频点");
            return count == 1 ? 1 : 2;
        }

        public static void Validate(byte[] slots, byte[] anchors) {
            if (Mode(slots) == 0) return;
            foreach (int a in anchors) {
                if (a < 2 || a > 80) throw new InvalidDataException("锚点尚未就绪，请连接鼠标后再读取");
                foreach (int c in slots)
                    if (Math.Abs(c-a)<=2) throw new InvalidDataException((2400+c)+" MHz 距锚点 "+(2400+a)+" MHz 太近，至少需相隔 3 MHz");
            }
        }

        public static byte[] Request(byte[] slots, int nonce) {
            if (nonce==0) throw new ArgumentException("nonce");
            var q=new byte[65];
            q[4]=11; q[6]=0xf7; q[7]=(byte)(slots==null ? 0x45 : 0x46); q[8]=0x52;
            Array.Copy(BitConverter.GetBytes(nonce),0,q,9,4);
            if (slots!=null) { Mode(slots); Array.Copy(slots,0,q,13,5); }
            return q;
        }

        public static RadioPair Decode(byte[] q, byte[] a) {
            if (a.Length!=65 || q.Length!=65) return null;
            int s=a[0]==0 ? 1 : 0;
            if (a[s]!=2 && a[s]!=0xa0 && a[s]!=0xa1 && a[s]!=0xa3) return null;
            if (a[s+2]!=0 || a[s+4]!=0) return null;
            for (int i=5;i<12;i++) if (a[s+i]!=q[i+1]) return null;
            if (a[s]==0xa3) throw new IOException("接收器拒绝命令，请确认已更新 Crystal R45");
            if (a[s+3]!=22 || a[s+26]!=0x2d || a[s+27]!=0x45) return null;
            switch (a[s+24]) {
                case 0: break;
                case 1: throw new IOException("接收器拒绝了无效频表");
                case 2: throw new IOException("锚点发生变化或冲突，请重新读取");
                default: throw new IOException("接收器存储或写后校验失败，请重新读取");
            }
            var v=new RadioPair {
                Saved=new byte[5], Active=new byte[5], Origin=a[s+25],
                Anchors=new byte[]{a[s+18],a[s+19]}
            };
            Array.Copy(a,s+12,v.Saved,0,5);
            Array.Copy(a,s+20,v.Active,0,4);
            v.Active[4]=a[s+17];
            Mode(v.Saved);
            if (v.Origin>2) throw new IOException("接收器状态异常");
            return v;
        }

        static RadioPair Exchange(IntPtr handle, byte[] slots) {
            int id=Interlocked.Increment(ref serial);
            if (id==0) id=Interlocked.Increment(ref serial);
            byte[] q=Request(slots,id);
            if (!Native.SetFeature(handle,q)) throw new IOException("无法发送接收器命令");
            for (int i=0;i<24;i++) {
                Thread.Sleep(20);
                var a=new byte[65];
                if (!Native.GetFeature(handle,a)) throw new IOException("读取接收器失败");
                var result=Decode(q,a);
                if (result!=null) return result;
            }
            throw new IOException("未收到 R45 回复，请检查接收器版本和 USB 连接");
        }

        public static RadioPair ReadOrSave(RadioPair prior, byte[] slots) {
            var paths=Native.FindConfigPaths(0x0036);
            if (paths.Count!=1) throw new IOException("请只连接一个 Crystal 8K 接收器");
            string path=paths[0];
            IntPtr h=Native.Open(path);
            if (!Native.IsValid(h)) throw new IOException("无法打开 Crystal 8K 接收器");
            try {
                RadioPair v=Exchange(h,null);
                if (slots!=null) {
                    if (prior==null || path!=prior.Path || !Equal(v.Saved,prior.Saved) || !Equal(v.Anchors,prior.Anchors))
                        throw new IOException("接收器、频表或锚点已变化，请先重新读取");
                    Validate(slots,v.Anchors);
                    if (!Equal(v.Saved,slots)) {
                        RadioPair ack=Exchange(h,slots);
                        if (!Equal(ack.Saved,slots)) throw new IOException("写入回复不符，请重新读取");
                        v=Exchange(h,null);
                        if (!Equal(v.Saved,slots)) throw new IOException("频表读回不符，请重新读取");
                    }
                }
                v.Path=path;
                return v;
            } finally { Native.Close(h); }
        }
    }
}
