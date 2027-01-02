
void FUN_0e0b9e84(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  
  iVar1 = (uint)*(byte *)(DAT_0e0b9ea8 + param_1 + 0x48) * 0xc + DAT_0e0b9ea8;
  *(undefined4 *)(iVar1 + 0xc) = param_2;
  *(undefined4 *)(iVar1 + 0x10) = param_3;
  *(char *)(iVar1 + 0x14) = (char)param_1;
  *(int *)(DAT_0e0b9eac + 0x354) = 1 << (param_1 & 0xff);
  return;
}

