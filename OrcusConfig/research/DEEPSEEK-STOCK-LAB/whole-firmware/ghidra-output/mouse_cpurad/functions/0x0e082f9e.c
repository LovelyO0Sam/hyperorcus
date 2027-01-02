
undefined4 FUN_0e082f9e(int param_1,int param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  
  iVar1 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  if (4 < param_2 - 1U) {
    return 0xffffffea;
  }
  uVar2 = *(uint *)(iVar1 + 0x804);
  if ((uVar2 & 0x70) != 0) {
    return 0xffffff88;
  }
  if (param_3 == 0) {
    *(uint *)(iVar1 + 0x804) = uVar2 | param_2 << 4;
  }
  return 0;
}

