
undefined4 FUN_0e0c3b54(void)

{
  int *piVar1;
  byte *pbVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  *(short *)(DAT_0e0c3bc0 + 10) = *(short *)(DAT_0e0c3bc0 + 10) + 1;
  iVar4 = DAT_0e0c3bcc;
  piVar1 = DAT_0e0c3bc8;
  if (*DAT_0e0c3bc4 == '\0') {
    if (*DAT_0e0c3bc8 != 1) {
      return 0;
    }
    FUN_0e0c3fb4(2);
    iVar3 = FUN_0e0c3f6c(2,iVar4);
    pbVar2 = DAT_0e0c3bd0;
    if (iVar3 != 0) {
      uVar5 = *(undefined4 *)(iVar4 + 8);
      *(undefined4 *)DAT_0e0c3bd0 = *(undefined4 *)(iVar4 + 4);
      *(undefined4 *)(pbVar2 + 4) = uVar5;
      thunk_FUN_0e0bcf52(piVar1);
      iVar4 = FUN_0e0c41b8(pbVar2,8);
      if (iVar4 == 0) {
        *DAT_0e0c3bd4 = *pbVar2 & 0x1f;
        return 0;
      }
      return 1;
    }
  }
  else {
    *DAT_0e0c3bc4 = '\0';
  }
  thunk_FUN_0e0bcf52(piVar1);
  return 0;
}

