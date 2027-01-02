
void FUN_0e0c551e(void)

{
  int iVar1;
  undefined4 extraout_r1;
  undefined4 uVar2;
  undefined1 in_r3;
  int unaff_r4;
  
  uVar2 = DAT_0e0c56d4;
  *(undefined1 *)(unaff_r4 + 4) = in_r3;
  FUN_0e0c462c(uVar2);
  iVar1 = FUN_0e0c2328();
  if (iVar1 != 0) {
    FUN_0e0c233e(DAT_0e0c56d4);
  }
  FUN_0e0c233e(DAT_0e0c56d8,1);
  FUN_0e0c233e(DAT_0e0c56dc,0);
  iVar1 = DAT_0e0c56e4;
  if (*(char *)(unaff_r4 + 8) != '\0') {
    uVar2 = *DAT_0e0c56e0;
    *(char *)(unaff_r4 + 8) = (char)extraout_r1;
    *(undefined4 *)(iVar1 + 0x10) = uVar2;
    uVar2 = DAT_0e0c56ec;
    *(undefined2 *)(iVar1 + 8) = *DAT_0e0c56e8;
    *(undefined1 *)(iVar1 + 0xf) = *DAT_0e0c56f0;
    FUN_0e0c4b6c(uVar2,1);
    FUN_0e0c233e();
    FUN_0e0c233e(DAT_0e0c56f4,extraout_r1);
  }
  if (*(int *)(DAT_0e0c5160 + 0x214) == 1) {
    *(undefined4 *)(DAT_0e0c5160 + 0x214) = 0;
  }
  return;
}

