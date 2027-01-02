
void FUN_230025e8(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int *piVar1;
  int *piVar2;
  int *piVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  char cVar6;
  char cVar7;
  int *piVar8;
  int iVar9;
  uint extraout_r3;
  uint extraout_r3_00;
  uint uVar10;
  
  piVar3 = DAT_230027bc;
  piVar2 = DAT_230027b8;
  piVar1 = DAT_230027b4;
  iVar9 = *DAT_230027b4;
  cVar6 = thunk_FUN_0e069b00(*(undefined1 *)(iVar9 + 1),*(undefined1 *)(iVar9 + 2),param_3,iVar9,
                             param_1);
  iVar9 = *piVar2;
  cVar7 = thunk_FUN_0e069b00(*(undefined1 *)(iVar9 + 1),*(undefined1 *)(iVar9 + 2));
  puVar4 = DAT_230027c0;
  iVar9 = *piVar3;
  piVar8 = (int *)*DAT_230027c0;
  *(uint *)(*piVar8 + (*(byte *)(iVar9 + 5) + 0x144) * 4) =
       DAT_230027c4 | (uint)*(ushort *)(iVar9 + 3) << 4;
  *(undefined4 *)(*piVar8 + (uint)*(byte *)(iVar9 + 5) * 4) = 1;
  iVar9 = *piVar3;
  *(uint *)(*(int *)*puVar4 + (*(byte *)(iVar9 + 5) + 0x144) * 4) =
       DAT_230027c8 | (uint)*(ushort *)(iVar9 + 3) << 4;
  uVar5 = DAT_230027d0;
  *(undefined4 *)(DAT_230027cc + 0x148) = 0;
  iVar9 = thunk_FUN_0e0802e6(uVar5);
  if (iVar9 != 1) {
    return;
  }
  if (cVar6 == '\0') {
    if (*DAT_230027d4 == '\0') goto LAB_23002700;
    *DAT_230027d4 = '\0';
    uVar10 = (uint)*(byte *)(*piVar1 + 6);
    if (*(char *)(*piVar1 + 6) < '\0') {
      uVar10 = uVar10 & 0x7f;
    }
    if ((*(char *)(uVar10 * 0xc + DAT_230027d8 + 10) == '\0') &&
       ((((iVar9 = thunk_FUN_0e06c138(), iVar9 == 0 ||
          (*(char *)((uint)*(byte *)(DAT_230027dc + 4) * 0xe9 + DAT_230027dc + 0x17) == '\x01')) &&
         (iVar9 = (uint)*DAT_230027e0 * 7 + uVar10 * 0x10 + DAT_230027e4,
         *(char *)(iVar9 + 2) == '\x01')) &&
        ((*(byte *)(iVar9 + 4) - 1 < 5 && (iVar9 = thunk_FUN_0e06ffc8(), iVar9 == 1)))))) {
      uVar10 = thunk_FUN_0e0802e6(DAT_230027e8);
      FUN_23004b6c((uVar10 | extraout_r3) & 0xff);
    }
  }
  else {
    if (*DAT_230027d4 != '\0') goto LAB_23002700;
    *DAT_230027d4 = '\x01';
  }
  thunk_FUN_0e06c63c();
LAB_23002700:
  if (cVar7 == '\0') {
    if (*DAT_230027ec == '\0') {
      return;
    }
    *DAT_230027ec = '\0';
    iVar9 = *piVar2;
    uVar10 = (uint)*(byte *)(iVar9 + 6);
    if (*(char *)(iVar9 + 6) < '\0') {
      uVar10 = uVar10 & 0x7f;
    }
    if ((((*(char *)(uVar10 * 0xc + DAT_230027d8 + 10) == '\0') &&
         ((iVar9 = thunk_FUN_0e06c138(), iVar9 == 0 ||
          (*(char *)((uint)*(byte *)(DAT_230027dc + 4) * 0xe9 + DAT_230027dc + 0x18) == '\x01'))))
        && (iVar9 = (uint)*DAT_230027e0 * 7 + uVar10 * 0x10 + DAT_230027e4,
           *(char *)(iVar9 + 2) == '\x01')) &&
       ((*(byte *)(iVar9 + 4) - 1 < 5 && (iVar9 = thunk_FUN_0e06ffc8(), iVar9 == 1)))) {
      uVar10 = thunk_FUN_0e0802e6(DAT_230027e8);
      FUN_23004b6c((uVar10 | extraout_r3_00) & 0xff);
    }
  }
  else {
    if (*DAT_230027ec != '\0') {
      return;
    }
    *DAT_230027ec = '\x01';
  }
                    /* WARNING: Could not recover jumptable at 0x230068e8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_230068ec)();
  return;
}

