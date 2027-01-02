
undefined4 FUN_0e0bf1be(undefined4 param_1,int param_2)

{
  undefined4 uVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(*(int *)(param_2 + 0x1a) + 8) + 0x10);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return 0xffffff7a;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0bf1c8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar1 = (*UNRECOVERED_JUMPTABLE)();
  return uVar1;
}

