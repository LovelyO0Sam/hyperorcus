
undefined4 FUN_23001838(void)

{
  int *piVar1;
  byte *pbVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  *(short *)(DAT_230018a4 + 10) = *(short *)(DAT_230018a4 + 10) + 1;
  iVar4 = DAT_230018b0;
  piVar1 = DAT_230018ac;
  if (*DAT_230018a8 == '\0') {
    if (*DAT_230018ac != 1) {
      return 0;
    }
    FUN_23001c98(2);
    iVar3 = FUN_23001c50(2,iVar4);
    pbVar2 = DAT_230018b4;
    if (iVar3 != 0) {
      uVar5 = *(undefined4 *)(iVar4 + 8);
      *(undefined4 *)DAT_230018b4 = *(undefined4 *)(iVar4 + 4);
      *(undefined4 *)(pbVar2 + 4) = uVar5;
      thunk_FUN_0e0bcf52(piVar1);
      iVar4 = FUN_23001e9c(pbVar2,8);
      if (iVar4 == 0) {
        *DAT_230018b8 = *pbVar2 & 0x1f;
        return 0;
      }
      return 1;
    }
  }
  else {
    *DAT_230018a8 = '\0';
  }
  thunk_FUN_0e0bcf52(piVar1);
  return 0;
}

