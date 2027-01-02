
void FUN_0e03eb28(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  
  iVar1 = (uint)*(byte *)(DAT_0e03eb4c + param_1 + 0x24) * 0xc + DAT_0e03eb4c;
  *(undefined4 *)(iVar1 + 0xc) = param_2;
  *(undefined4 *)(iVar1 + 0x10) = param_3;
  *(char *)(iVar1 + 0x14) = (char)param_1;
  *(int *)(DAT_0e03eb50 + 0x334) = 1 << (param_1 & 0xff);
  return;
}

