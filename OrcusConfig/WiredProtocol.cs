using System;
namespace OrcusConfig {
partial class Orcus {
    public static int Word(byte[] data,int offset) { return BitConverter.ToUInt16(data,offset); }
    static void ValidateUsb(byte[] data) {
        Check(data!=null && data.Length==30 && data[3]<=6 &&
              (data[2]==0 || (data[2]>=16 && data[2]<=110)),"有线同步状态无效。");
    }
    public State ConfigureUsb(int lead,bool persist) {
        Check(lead==0 || (lead>=16 && lead<=110),"有线提前量应为 16–110 μs。");
        var before=Run();
        Check(before.Usb!=null,"请先安装 ZERO β3 或更新版本 鼠标固件。");
        var ack=Command(50,30,(byte)lead);
        ValidateUsb(ack);
        Check(ack[2]==lead,"有线设置应答不一致。");
        var after=Run();
        Check(after.Usb!=null && after.Values.UsbLead==lead,"有线设置回读失败。");
        if(persist) {
            CanSave(after);
            Check(Stored(true)==after.Mode && after.SameFeel(lastRecord) && after.Values.MatchesRecord(lastRecord),"保存应答不一致。");
            after=Run();
            Check(after.Usb!=null && after.Values.UsbLead==lead && after.Values.MatchesRecord(after.Record)
                && after.SameFeel(after.Record),"板载设置回读失败。");
        }
        return after;
    }
}
}
