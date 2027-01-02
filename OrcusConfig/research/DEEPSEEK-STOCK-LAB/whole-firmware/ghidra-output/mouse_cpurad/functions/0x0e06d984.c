
undefined4 FUN_0e06d984(void)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  
  iVar2 = FUN_0e080468(DAT_0e06d9d4);
  piVar1 = DAT_0e06d9d8;
  uVar3 = 0;
  if (iVar2 != 0) {
    iVar4 = 100;
    iVar2 = *DAT_0e06d9d8;
    *(undefined4 *)(iVar2 + 0x104) = 0;
    *(undefined4 *)(iVar2 + 4) = 1;
    do {
      if (*(int *)(*piVar1 + 0x104) != 0) goto LAB_0e06d9bc;
      thunk_FUN_0e085394(1);
      iVar4 = iVar4 + -1;
    } while (iVar4 != 0);
    iVar2 = *piVar1;
    *(undefined4 *)(iVar2 + 0x500) = 0;
    *(undefined4 *)(iVar2 + 0x500) = 7;
LAB_0e06d9bc:
    FUN_0e080412(7);
    FUN_0e08046e(DAT_0e06d9dc,1);
    FUN_0e07d804(DAT_0e06d9e0);
    uVar3 = 1;
  }
  return uVar3;
}

