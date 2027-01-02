
void FUN_2300272c(int param_1)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *puVar5;
  uint uVar6;
  code *UNRECOVERED_JUMPTABLE;
  
  if (param_1 == 1) {
    FUN_23002320();
    *DAT_230027d0 = 0;
    iVar2 = DAT_230027d4;
    *(undefined1 *)(DAT_230027d4 + 4) = 0;
    *(undefined1 *)(iVar2 + 8) = 1;
    *DAT_230027d8 = 10;
    UNRECOVERED_JUMPTABLE = *(code **)(DAT_230027dc + 0x24);
  }
  else {
    if (param_1 != 0) {
      return;
    }
    FUN_23002320();
    uVar3 = DAT_230027e0;
    *(undefined1 *)(DAT_230027d4 + 8) = 0;
    *DAT_230027d0 = 0;
    iVar2 = DAT_230027dc;
    uVar6 = func_0x23000030(uVar3);
    puVar5 = DAT_230027e8;
    iVar4 = DAT_230027e4;
    cVar1 = *(char *)(iVar2 + 0xe);
    if (cVar1 == '\0') {
      *DAT_230027e8 = *(undefined1 *)(DAT_230027e4 + uVar6 % 0x27);
      puVar5[1] = *(undefined1 *)(iVar4 + (uVar6 + 0x14) % 0x27);
    }
    else if (cVar1 == '\x01') {
      DAT_230027e8[2] = *(undefined1 *)(DAT_230027e4 + (uVar6 + 10) % 0x27);
      puVar5[3] = *(undefined1 *)(iVar4 + (uVar6 + 0x1e) % 0x27);
    }
    FUN_23002118();
    *DAT_230027d8 = 0xb;
    UNRECOVERED_JUMPTABLE = *(code **)(iVar2 + 0x2c);
  }
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x23002756. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

