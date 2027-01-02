
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e076658(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  code *UNRECOVERED_JUMPTABLE;
  
  if (*DAT_0e076688 == '\0') {
    *DAT_0e076688 = '\x01';
    return;
  }
  iVar1 = FUN_0e0859e0();
  uVar2 = DAT_0e076690;
  if (iVar1 != 0) {
    *DAT_0e07668c = (char)param_1;
    FUN_0e07da7c(uVar2);
    return;
  }
  if (param_1 == 0) {
    iVar1 = FUN_0e07cb38(0,0);
    if (iVar1 == 0) {
      uVar2 = 0;
    }
    else {
      uVar2 = 0xfffffffb;
    }
    UNRECOVERED_JUMPTABLE = (code *)*_DAT_0e076644;
  }
  else {
    iVar1 = FUN_0e07cb38(1,0);
    if (iVar1 == 0) {
      return;
    }
    uVar2 = 0xfffffffb;
    UNRECOVERED_JUMPTABLE = (code *)*_DAT_0e076644;
  }
                    /* WARNING: Could not recover jumptable at 0x0e07662a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(_DAT_0e076648,uVar2);
  return;
}

