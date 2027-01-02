
void FUN_23003202(void)

{
  int iVar1;
  undefined4 extraout_r1;
  undefined4 uVar2;
  undefined1 in_r3;
  int unaff_r4;
  
  uVar2 = DAT_230033b8;
  *(undefined1 *)(unaff_r4 + 4) = in_r3;
  FUN_23002310(uVar2);
  iVar1 = func_0x2300000c();
  if (iVar1 != 0) {
    func_0x23000022(DAT_230033b8);
  }
  func_0x23000022(DAT_230033bc,1);
  func_0x23000022(DAT_230033c0,0);
  iVar1 = DAT_230033c8;
  if (*(char *)(unaff_r4 + 8) != '\0') {
    uVar2 = *DAT_230033c4;
    *(char *)(unaff_r4 + 8) = (char)extraout_r1;
    *(undefined4 *)(iVar1 + 0x10) = uVar2;
    uVar2 = DAT_230033d0;
    *(undefined2 *)(iVar1 + 8) = *DAT_230033cc;
    *(undefined1 *)(iVar1 + 0xf) = *DAT_230033d4;
    FUN_23002850(uVar2,1);
    func_0x23000022();
    func_0x23000022(DAT_230033d8,extraout_r1);
  }
  if (*(int *)(DAT_23002e44 + 0x214) == 1) {
    *(undefined4 *)(DAT_23002e44 + 0x214) = 0;
  }
  return;
}

