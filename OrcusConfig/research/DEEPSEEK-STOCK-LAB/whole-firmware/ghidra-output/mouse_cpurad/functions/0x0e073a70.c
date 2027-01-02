
void FUN_0e073a70(void)

{
  code *UNRECOVERED_JUMPTABLE;
  
  FUN_0e073a3c();
  if (((undefined4 *)*DAT_0e073a88 == (undefined4 *)0x0) ||
     (UNRECOVERED_JUMPTABLE = *(code **)*DAT_0e073a88, UNRECOVERED_JUMPTABLE == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e073a84. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

