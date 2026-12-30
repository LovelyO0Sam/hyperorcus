# Read only the active USB parents for ORCUS / Crystal. No reset or configuration IOCTL.
$ErrorActionPreference='Stop'
if(-not ('OrcusPortQuery' -as [type])){
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
using System.ComponentModel;
public static class OrcusPortQuery {
    [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode)]
    static extern int CM_Get_Device_Interface_List_SizeW(out uint size,ref Guid cls,string id,uint flags);
    [DllImport("cfgmgr32.dll",CharSet=CharSet.Unicode)]
    static extern int CM_Get_Device_Interface_ListW(ref Guid cls,string id,[Out]char[] list,uint size,uint flags);
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode)]
    static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr sa,uint create,uint flags,IntPtr extra);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool DeviceIoControl(SafeFileHandle handle,uint op,byte[] input,int inSize,[Out]byte[] output,int outSize,out int count,IntPtr ov);
    public static byte[] Read(string parent,uint index,ushort pid) {
        if(index==0 || (pid!=0x42 && pid!=0x36)) throw new ArgumentException();
        Guid hub=new Guid("f18a0e88-c30c-11d0-8815-00a0c906bed8");
        uint n;
        if(CM_Get_Device_Interface_List_SizeW(out n,ref hub,parent,0)!=0 || n<2 || n>65536)
            throw new InvalidOperationException("missing hub");
        char[] raw=new char[n];
        if(CM_Get_Device_Interface_ListW(ref hub,parent,raw,n,0)!=0)throw new InvalidOperationException("hub changed");
        string[] paths=new string(raw).Split(new[]{'\0'},StringSplitOptions.RemoveEmptyEntries);
        if(paths.Length!=1) throw new InvalidOperationException("ambiguous hub");
        using(var handle=CreateFileW(paths[0],0,3,IntPtr.Zero,3,0,IntPtr.Zero)){
            if(handle.IsInvalid)throw new Win32Exception(Marshal.GetLastWin32Error());
            // usbioctl.h, pack(1): 35-byte header followed by USB_PIPE_INFO[11 bytes each].
            byte[] data=new byte[35+32*11];
            int got;
            if(!DeviceIoControl(handle,0x220448,BitConverter.GetBytes(index),4,data,data.Length,out got,IntPtr.Zero))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            int pipes=BitConverter.ToInt32(data,27);
            if(got<35 || BitConverter.ToUInt32(data,0)!=index || data[4]!=18 || data[5]!=1 ||
               BitConverter.ToUInt16(data,12)!=0x37b0 || BitConverter.ToUInt16(data,14)!=pid ||
               data[22]==0 || data[24]!=0 || BitConverter.ToInt32(data,31)!=1 ||
               pipes<1 || pipes>32 || got<35+11*pipes)throw new InvalidOperationException("port identity/status mismatch");
            return data;
        }
    }
}
"@
}
$targets=Get-PnpDevice -PresentOnly -Class USB | Where-Object InstanceId -Match '^USB\\VID_37B0&PID_00(42|36)\\'
$result=@(foreach($device in $targets){
    $code=$device.InstanceId.Substring(17,4)
    $parent=(Get-PnpDeviceProperty -InstanceId $device.InstanceId -KeyName DEVPKEY_Device_Parent).Data
    $port=(Get-PnpDeviceProperty -InstanceId $device.InstanceId -KeyName DEVPKEY_Device_Address).Data
    $data=[OrcusPortQuery]::Read($parent,$port,[Convert]::ToUInt16($code,16))
    $pipes=[BitConverter]::ToUInt32($data,27)
    $endpoints=@(for($i=0;$i -lt $pipes;$i++){
        $j=35+11*$i
        if($data[$j] -ne 7 -or $data[$j+1] -ne 5){throw 'invalid endpoint descriptor'}
        if(($data[$j+2] -band 128) -eq 0 -or ($data[$j+3] -band 3) -ne 3){continue}
        $ival=$data[$j+6]
        $period=if($data[23] -eq 2 -and $ival -ge 1 -and $ival -le 16){125 -shl ($ival-1)}else{$null}
        [ordered]@{address=('0x{0:X2}' -f $data[$j+2]);max_packet=([BitConverter]::ToUInt16($data,$j+4) -band 2047);bInterval=$ival;hs_service_us=$period}
    })
    [ordered]@{pid=$code;speed_code=$data[23];config=$data[22];interrupt_in=$endpoints}
})
ConvertTo-Json -InputObject $result -Depth 4
