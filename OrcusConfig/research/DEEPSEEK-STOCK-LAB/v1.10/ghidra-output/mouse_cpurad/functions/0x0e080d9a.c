
undefined4 FUN_0e080d9a(int *param_1)

{
  undefined4 uVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  UNRECOVERED_JUMPTABLE = (code *)**(undefined4 **)(*param_1 + 8);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return 0xffffffa8;
  }
                    /* WARNING: Could not recover jumptable at 0x0e080da6. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar1 = (*UNRECOVERED_JUMPTABLE)(*param_1,param_1[1],0);
  return uVar1;
}

