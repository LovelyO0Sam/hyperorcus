
undefined4 FUN_0e06f078(uint param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar1 = DAT_0e06f0a8;
  iVar3 = 0;
  while ((iVar2 = iVar3 * 0x44 + iVar1, *(ushort *)(iVar2 + 0x19) != param_1 ||
         (*(int *)(iVar2 + 0x57) == 0))) {
    iVar3 = iVar3 + 1;
    FUN_0e06e704();
    if (iVar3 == 0x14) {
      return 0;
    }
  }
  return 1;
}

