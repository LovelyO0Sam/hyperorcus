
void FUN_0e03f030(ushort *param_1,int param_2)

{
  uint uVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  if ((int)((uint)*param_1 << 0x10) < 0) {
    FUN_0e042936(param_1 + 3,param_2 + -6);
  }
  else {
    uVar1 = (*param_1 & 0x3fff) >> 8;
    if (uVar1 < 0xc) {
      UNRECOVERED_JUMPTABLE = *(code **)(DAT_0e03f05c + uVar1 * 4);
      if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e03f05a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        (*UNRECOVERED_JUMPTABLE)();
        return;
      }
    }
  }
  return;
}

