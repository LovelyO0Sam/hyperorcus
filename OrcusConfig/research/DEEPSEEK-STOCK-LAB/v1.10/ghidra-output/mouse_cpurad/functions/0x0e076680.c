
void FUN_0e076680(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  code *UNRECOVERED_JUMPTABLE;
  
  if (*DAT_0e0766b0 == '\0') {
    *DAT_0e0766b0 = '\x01';
    return;
  }
  iVar1 = FUN_0e085a4c();
  uVar2 = DAT_0e0766b8;
  if (iVar1 != 0) {
    *DAT_0e0766b4 = (char)param_1;
    FUN_0e07dab4(uVar2);
    return;
  }
  if (param_1 == 0) {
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

