
void FUN_0e07b078(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  
  iVar1 = (uint)*(byte *)(DAT_0e07b09c + param_1 + 0x48) * 0xc + DAT_0e07b09c;
  *(undefined4 *)(iVar1 + 0xc) = param_2;
  *(undefined4 *)(iVar1 + 0x10) = param_3;
  *(char *)(iVar1 + 0x14) = (char)param_1;
  *(int *)(DAT_0e07b0a0 + 0x354) = 1 << (param_1 & 0xff);
  return;
}

