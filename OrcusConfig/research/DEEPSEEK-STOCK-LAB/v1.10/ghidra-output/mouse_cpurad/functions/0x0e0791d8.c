
undefined4 FUN_0e0791d8(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar1 = *(int *)(param_1 + 0x10);
  iVar3 = *(int *)(DAT_0e0791f4 + 0xd8);
  *(int *)(iVar1 + 0x78) = iVar3;
  if (iVar3 == -1) {
    return 0xffffffed;
  }
  uVar2 = FUN_0e079190(iVar1,2,DAT_0e0791f8);
  return uVar2;
}

