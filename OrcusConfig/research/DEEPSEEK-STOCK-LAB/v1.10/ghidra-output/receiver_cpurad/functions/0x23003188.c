
void FUN_23003188(undefined4 param_1,undefined4 param_2,uint *param_3,uint param_4)

{
  char cVar1;
  int iVar2;
  char *pcVar3;
  undefined4 extraout_r1;
  undefined4 uVar4;
  int unaff_r4;
  int unaff_r6;
  int unaff_r7;
  
  *param_3 = param_4 >> 2;
  if (-1 < (int)((param_4 >> 2) << 0x1f)) {
    *DAT_230033a0 = 1;
  }
  cVar1 = *(char *)(unaff_r4 + 0x10b);
  *DAT_230033a4 = 0;
  if (unaff_r7 != 0) {
    if ((((cVar1 != -0x58) &&
         (*(short *)(unaff_r6 + 4) = *(short *)(unaff_r6 + 4) + 1, cVar1 != -0x57)) &&
        (iVar2 = FUN_23003910(), iVar2 == 0)) && (2 < *(byte *)(unaff_r4 + 0x109))) {
      pcVar3 = DAT_230033a8 + 1;
      *DAT_230033a8 = *(byte *)(unaff_r4 + 0x109) - 1;
      thunk_FUN_0e0c27fa(pcVar3,DAT_230033ac);
      FUN_23002274();
    }
    if (*DAT_230033b0 == '\0') {
      *DAT_230033b4 = 0;
    }
  }
  if ((*(char *)(unaff_r4 + 0x10b) == -0x57) && (*DAT_230033b0 != '\x01')) {
    *DAT_230033b0 = '\x01';
  }
  uVar4 = DAT_230033b8;
  if (*(char *)(unaff_r4 + 4) == '\0') {
    *(undefined1 *)(unaff_r4 + 4) = 1;
    FUN_23002310(uVar4);
    iVar2 = func_0x2300000c();
    if (iVar2 != 0) {
      func_0x23000022(DAT_230033b8);
    }
    func_0x23000022(DAT_230033bc,1);
    func_0x23000022(DAT_230033c0,0);
    iVar2 = DAT_230033c8;
    if (*(char *)(unaff_r4 + 8) != '\0') {
      uVar4 = *DAT_230033c4;
      *(char *)(unaff_r4 + 8) = (char)extraout_r1;
      *(undefined4 *)(iVar2 + 0x10) = uVar4;
      uVar4 = DAT_230033d0;
      *(undefined2 *)(iVar2 + 8) = *DAT_230033cc;
      *(undefined1 *)(iVar2 + 0xf) = *DAT_230033d4;
      FUN_23002850(uVar4,1);
      func_0x23000022();
      func_0x23000022(DAT_230033d8,extraout_r1);
    }
  }
  if (*(int *)(DAT_23002e44 + 0x214) == 1) {
    *(undefined4 *)(DAT_23002e44 + 0x214) = 0;
  }
  return;
}

