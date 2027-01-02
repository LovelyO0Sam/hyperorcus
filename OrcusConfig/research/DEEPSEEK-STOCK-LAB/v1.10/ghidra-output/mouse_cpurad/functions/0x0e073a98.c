
void FUN_0e073a98(void)

{
  code *UNRECOVERED_JUMPTABLE;
  
  FUN_0e073a64();
  if (((undefined4 *)*DAT_0e073ab0 == (undefined4 *)0x0) ||
     (UNRECOVERED_JUMPTABLE = *(code **)*DAT_0e073ab0, UNRECOVERED_JUMPTABLE == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e073aac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

