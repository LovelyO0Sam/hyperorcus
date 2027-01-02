
void FUN_0e08aff0(undefined4 param_1,undefined4 param_2,undefined4 param_3)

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
  
  piVar3 = DAT_0e08b1c4;
  piVar2 = DAT_0e08b1c0;
  piVar1 = DAT_0e08b1bc;
  iVar9 = *DAT_0e08b1bc;
  cVar6 = thunk_FUN_0e069b00(*(undefined1 *)(iVar9 + 1),*(undefined1 *)(iVar9 + 2),param_3,iVar9,
                             param_1);
  iVar9 = *piVar2;
  cVar7 = thunk_FUN_0e069b00(*(undefined1 *)(iVar9 + 1),*(undefined1 *)(iVar9 + 2));
  puVar4 = DAT_0e08b1c8;
  iVar9 = *piVar3;
  piVar8 = (int *)*DAT_0e08b1c8;
  *(uint *)(*piVar8 + (*(byte *)(iVar9 + 5) + 0x144) * 4) =
       DAT_0e08b1cc | (uint)*(ushort *)(iVar9 + 3) << 4;
  *(undefined4 *)(*piVar8 + (uint)*(byte *)(iVar9 + 5) * 4) = 1;
  iVar9 = *piVar3;
  *(uint *)(*(int *)*puVar4 + (*(byte *)(iVar9 + 5) + 0x144) * 4) =
       DAT_0e08b1d0 | (uint)*(ushort *)(iVar9 + 3) << 4;
  uVar5 = DAT_0e08b1d8;
  *(undefined4 *)(DAT_0e08b1d4 + 0x148) = 0;
  iVar9 = thunk_FUN_0e08031e(uVar5);
  if (iVar9 != 1) {
    return;
  }
  if (cVar6 == '\0') {
    if (*DAT_0e08b1dc == '\0') goto LAB_0e08b108;
    *DAT_0e08b1dc = '\0';
    uVar10 = (uint)*(byte *)(*piVar1 + 6);
    if (*(char *)(*piVar1 + 6) < '\0') {
      uVar10 = uVar10 & 0x7f;
    }
    if ((*(char *)(uVar10 * 0xc + DAT_0e08b1e0 + 10) == '\0') &&
       ((((iVar9 = thunk_FUN_0e06c05c(), iVar9 == 0 ||
          (*(char *)((uint)*(byte *)(DAT_0e08b1e4 + 4) * 0xe9 + DAT_0e08b1e4 + 0x17) == '\x01')) &&
         (iVar9 = (uint)*DAT_0e08b1e8 * 7 + uVar10 * 0x10 + DAT_0e08b1ec,
         *(char *)(iVar9 + 2) == '\x01')) &&
        ((*(byte *)(iVar9 + 4) - 1 < 5 && (iVar9 = thunk_FUN_0e06fff0(), iVar9 == 1)))))) {
      uVar10 = thunk_FUN_0e08031e(DAT_0e08b1f0);
      FUN_0e08d574((uVar10 | extraout_r3) & 0xff);
    }
  }
  else {
    if (*DAT_0e08b1dc != '\0') goto LAB_0e08b108;
    *DAT_0e08b1dc = '\x01';
  }
  thunk_FUN_0e06c670();
LAB_0e08b108:
  if (cVar7 == '\0') {
    if (*DAT_0e08b1f4 == '\0') {
      return;
    }
    *DAT_0e08b1f4 = '\0';
    iVar9 = *piVar2;
    uVar10 = (uint)*(byte *)(iVar9 + 6);
    if (*(char *)(iVar9 + 6) < '\0') {
      uVar10 = uVar10 & 0x7f;
    }
    if ((((*(char *)(uVar10 * 0xc + DAT_0e08b1e0 + 10) == '\0') &&
         ((iVar9 = thunk_FUN_0e06c05c(), iVar9 == 0 ||
          (*(char *)((uint)*(byte *)(DAT_0e08b1e4 + 4) * 0xe9 + DAT_0e08b1e4 + 0x18) == '\x01'))))
        && (iVar9 = (uint)*DAT_0e08b1e8 * 7 + uVar10 * 0x10 + DAT_0e08b1ec,
           *(char *)(iVar9 + 2) == '\x01')) &&
       ((*(byte *)(iVar9 + 4) - 1 < 5 && (iVar9 = thunk_FUN_0e06fff0(), iVar9 == 1)))) {
      uVar10 = thunk_FUN_0e08031e(DAT_0e08b1f0);
      FUN_0e08d574((uVar10 | extraout_r3_00) & 0xff);
    }
  }
  else {
    if (*DAT_0e08b1f4 != '\0') {
      return;
    }
    *DAT_0e08b1f4 = '\x01';
  }
                    /* WARNING: Could not recover jumptable at 0x0e08f340. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_0e08f344)();
  return;
}

