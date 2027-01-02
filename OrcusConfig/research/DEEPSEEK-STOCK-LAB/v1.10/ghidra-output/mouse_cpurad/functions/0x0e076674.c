
void FUN_0e076674(void)

{
  int iVar1;
  undefined4 uVar2;
  code *UNRECOVERED_JUMPTABLE;
  
  if (*DAT_0e07667c == '\0') {
    iVar1 = FUN_0e07cb70(0,0);
    if (iVar1 == 0) {
      uVar2 = 0;
    }
    else {
      uVar2 = 0xfffffffb;
    }
    UNRECOVERED_JUMPTABLE = (code *)*DAT_0e07666c;
  }
  else {
    iVar1 = FUN_0e07cb70(1,0);
    if (iVar1 == 0) {
      return;
    }
    uVar2 = 0xfffffffb;
    UNRECOVERED_JUMPTABLE = (code *)*DAT_0e07666c;
  }
                    /* WARNING: Could not recover jumptable at 0x0e076652. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(DAT_0e076670,uVar2);
  return;
}

