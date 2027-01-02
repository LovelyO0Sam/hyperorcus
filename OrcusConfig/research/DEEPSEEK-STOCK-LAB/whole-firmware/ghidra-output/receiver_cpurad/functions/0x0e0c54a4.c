
void FUN_0e0c54a4(undefined4 param_1,undefined4 param_2,uint *param_3,uint param_4)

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
    *DAT_0e0c56bc = 1;
  }
  cVar1 = *(char *)(unaff_r4 + 0x10b);
  *DAT_0e0c56c0 = 0;
  if (unaff_r7 != 0) {
    if ((((cVar1 != -0x58) &&
         (*(short *)(unaff_r6 + 4) = *(short *)(unaff_r6 + 4) + 1, cVar1 != -0x57)) &&
        (iVar2 = FUN_0e0c5c2c(), iVar2 == 0)) && (2 < *(byte *)(unaff_r4 + 0x109))) {
      pcVar3 = DAT_0e0c56c4 + 1;
      *DAT_0e0c56c4 = *(byte *)(unaff_r4 + 0x109) - 1;
      thunk_FUN_0e0c27fa(pcVar3,DAT_0e0c56c8);
      FUN_0e0c4590();
    }
    if (*DAT_0e0c56cc == '\0') {
      *DAT_0e0c56d0 = 0;
    }
  }
  if ((*(char *)(unaff_r4 + 0x10b) == -0x57) && (*DAT_0e0c56cc != '\x01')) {
    *DAT_0e0c56cc = '\x01';
  }
  uVar4 = DAT_0e0c56d4;
  if (*(char *)(unaff_r4 + 4) == '\0') {
    *(undefined1 *)(unaff_r4 + 4) = 1;
    FUN_0e0c462c(uVar4);
    iVar2 = FUN_0e0c2328();
    if (iVar2 != 0) {
      FUN_0e0c233e(DAT_0e0c56d4);
    }
    FUN_0e0c233e(DAT_0e0c56d8,1);
    FUN_0e0c233e(DAT_0e0c56dc,0);
    iVar2 = DAT_0e0c56e4;
    if (*(char *)(unaff_r4 + 8) != '\0') {
      uVar4 = *DAT_0e0c56e0;
      *(char *)(unaff_r4 + 8) = (char)extraout_r1;
      *(undefined4 *)(iVar2 + 0x10) = uVar4;
      uVar4 = DAT_0e0c56ec;
      *(undefined2 *)(iVar2 + 8) = *DAT_0e0c56e8;
      *(undefined1 *)(iVar2 + 0xf) = *DAT_0e0c56f0;
      FUN_0e0c4b6c(uVar4,1);
      FUN_0e0c233e();
      FUN_0e0c233e(DAT_0e0c56f4,extraout_r1);
    }
  }
  if (*(int *)(DAT_0e0c5160 + 0x214) == 1) {
    *(undefined4 *)(DAT_0e0c5160 + 0x214) = 0;
  }
  return;
}

