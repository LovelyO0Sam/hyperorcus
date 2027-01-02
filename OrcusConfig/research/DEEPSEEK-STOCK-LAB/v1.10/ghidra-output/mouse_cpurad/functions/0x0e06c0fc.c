
void FUN_0e06c0fc(void)

{
  undefined4 *puVar1;
  
  FUN_0e06bffc();
  FUN_0e06c098();
  *DAT_0e06c168 = 0;
  FUN_0e088668(DAT_0e06c170,(uint)*(byte *)(DAT_0e06c16c + 4) * 0xe9 + DAT_0e06c16c + 0x6f,0x80);
  *DAT_0e06c174 = 3;
  puVar1 = DAT_0e06c178;
  *DAT_0e06c178 = 0;
  *(undefined1 *)(puVar1 + 1) = 0;
  FUN_0e06c02c();
  *DAT_0e06c180 =
       (ushort)(1 << (*(byte *)(DAT_0e06c17c + 0x14) & 0x7f)) |
       (ushort)(1 << (*(byte *)(DAT_0e06c17c + 0x1b) & 0x7f)) |
       (ushort)(1 << *(sbyte *)(DAT_0e06c17c + 0x29)) | *DAT_0e06c180;
  return;
}

