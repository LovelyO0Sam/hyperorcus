
void FUN_0e0b3ce4(void)

{
  code *UNRECOVERED_JUMPTABLE;
  
  FUN_0e0b3cb0();
  if (((undefined4 *)*DAT_0e0b3cfc == (undefined4 *)0x0) ||
     (UNRECOVERED_JUMPTABLE = *(code **)*DAT_0e0b3cfc, UNRECOVERED_JUMPTABLE == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0b3cf8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

