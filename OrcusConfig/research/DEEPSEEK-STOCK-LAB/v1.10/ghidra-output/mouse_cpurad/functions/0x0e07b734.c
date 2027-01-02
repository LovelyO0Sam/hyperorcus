
void FUN_0e07b734(byte *param_1)

{
  int iVar1;
  uint uVar2;
  
  uVar2 = (uint)param_1[0x10];
  *(uint *)(uVar2 * 0x10 + 0x5f982518) =
       (param_1[1] & 1) << 0xc | (*param_1 & 7) << 8 |
       DAT_0e07b7a4 & (uint)*(ushort *)(param_1 + 2) << 0x10 | (param_1[6] & 7) << 0x1c |
       (param_1[5] & 1) << 0xb | (uint)(ushort)((ushort)param_1[4] << 0xf);
  iVar1 = DAT_0e07b7a8;
  *(undefined4 *)(DAT_0e07b7a8 + (uVar2 + 4) * 8) = *(undefined4 *)(param_1 + 8);
  *(undefined4 *)(iVar1 + (uVar2 + 4) * 8 + 4) = *(undefined4 *)(param_1 + 0xc);
  *(byte *)(iVar1 + 0x62) = *(byte *)(iVar1 + 0x62) | (byte)(1 << uVar2);
  return;
}

