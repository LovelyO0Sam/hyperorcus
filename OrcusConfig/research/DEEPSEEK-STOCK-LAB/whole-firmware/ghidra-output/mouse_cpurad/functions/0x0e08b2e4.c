
void FUN_0e08b2e4(undefined4 param_1)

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
    cVar1 = *DAT_0e08b31c;
    piVar4 = DAT_0e08b320;
    goto LAB_0e08b2f8;
  case 1:
    cVar1 = *DAT_0e08b324;
    piVar4 = DAT_0e08b328;
LAB_0e08b2f8:
    iVar3 = *piVar4;
    uVar5 = (uint)*(byte *)(iVar3 + 6);
    if (*(char *)(iVar3 + 6) < '\0') {
      uVar5 = uVar5 & 0x7f;
    }
    iVar2 = thunk_FUN_0e0802e6(DAT_0e08aef8);
    if (iVar2 == 0) {
      thunk_FUN_0e080306(DAT_0e08aef8,2);
      thunk_FUN_0e069b90(extraout_r1);
    }
    if (*(char *)(uVar5 * 0xc + DAT_0e08aefc + 10) == '\0') {
      FUN_0e08a738(*(undefined1 *)(iVar3 + 6),cVar1 != '\0');
      return;
    }
    return;
  case 2:
    UNRECOVERED_JUMPTABLE = (code *)*DAT_0e08b32c;
    break;
  case 3:
    UNRECOVERED_JUMPTABLE = (code *)DAT_0e08b32c[1];
    break;
  case 4:
    UNRECOVERED_JUMPTABLE = (code *)DAT_0e08b32c[2];
    break;
  default:
    goto switchD_0e08b2e8_default;
  }
  if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e08b30c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*UNRECOVERED_JUMPTABLE)();
    return;
  }
switchD_0e08b2e8_default:
  return;
}

