
undefined4 FUN_0e06d9a8(void)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  
  iVar2 = FUN_0e0804d4(DAT_0e06d9f8);
  piVar1 = DAT_0e06d9fc;
  uVar3 = 0;
  if (iVar2 != 0) {
    iVar4 = 100;
    iVar2 = *DAT_0e06d9fc;
    *(undefined4 *)(iVar2 + 0x104) = 0;
    *(undefined4 *)(iVar2 + 4) = 1;
    do {
      if (*(int *)(*piVar1 + 0x104) != 0) goto LAB_0e06d9e0;
      thunk_FUN_0e085400(1);
      iVar4 = iVar4 + -1;
    } while (iVar4 != 0);
    iVar2 = *piVar1;
    *(undefined4 *)(iVar2 + 0x500) = 0;
    *(undefined4 *)(iVar2 + 0x500) = 7;
LAB_0e06d9e0:
    FUN_0e08047e(7);
    FUN_0e0804da(DAT_0e06da00,1);
    FUN_0e07d83c(DAT_0e06da04);
    uVar3 = 1;
  }
  return uVar3;
}

