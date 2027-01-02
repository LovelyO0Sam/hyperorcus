
void FUN_230029cc(undefined4 param_1)

{
  char cVar1;
  int iVar2;
  undefined4 extraout_r1;
  int iVar3;
  int *piVar4;
  code *UNRECOVERED_JUMPTABLE;
  uint uVar5;
  
  switch(param_1) {
  case 0:
    cVar1 = *DAT_23002a04;
    piVar4 = DAT_23002a08;
    goto LAB_230029e0;
  case 1:
    cVar1 = *DAT_23002a0c;
    piVar4 = DAT_23002a10;
LAB_230029e0:
    iVar3 = *piVar4;
    uVar5 = (uint)*(byte *)(iVar3 + 6);
    if (*(char *)(iVar3 + 6) < '\0') {
      uVar5 = uVar5 & 0x7f;
    }
    iVar2 = thunk_FUN_0e0802e6(DAT_230025e0);
    if (iVar2 == 0) {
      thunk_FUN_0e080306(DAT_230025e0,2);
      thunk_FUN_0e069b90(extraout_r1);
    }
    if (*(char *)(uVar5 * 0xc + DAT_230025e4 + 10) == '\0') {
      FUN_23001e20(*(undefined1 *)(iVar3 + 6),cVar1 != '\0');
      return;
    }
    return;
  case 2:
    UNRECOVERED_JUMPTABLE = (code *)*DAT_23002a14;
    break;
  case 3:
    UNRECOVERED_JUMPTABLE = (code *)DAT_23002a14[1];
    break;
  case 4:
    UNRECOVERED_JUMPTABLE = (code *)DAT_23002a14[2];
    break;
  default:
    goto switchD_230029d0_default;
  }
  if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x230029f4. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*UNRECOVERED_JUMPTABLE)();
    return;
  }
switchD_230029d0_default:
  return;
}

