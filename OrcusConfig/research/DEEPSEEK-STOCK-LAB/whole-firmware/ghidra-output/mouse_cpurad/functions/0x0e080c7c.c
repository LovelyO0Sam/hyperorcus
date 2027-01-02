
undefined4 FUN_0e080c7c(int param_1)

{
  undefined4 uVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  if (param_1 == 0) {
    return 0xffffffea;
  }
  if (*(undefined4 **)(param_1 + 8) == (undefined4 *)0x0) {
    return 0xfffffffb;
  }
  UNRECOVERED_JUMPTABLE = (code *)**(undefined4 **)(param_1 + 8);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return 0;
  }
                    /* WARNING: Could not recover jumptable at 0x0e080c86. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar1 = (*UNRECOVERED_JUMPTABLE)();
  return uVar1;
}

