
undefined4 FUN_0e041f1c(int *param_1)

{
  undefined4 uVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  UNRECOVERED_JUMPTABLE = (code *)**(undefined4 **)(*param_1 + 8);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return 0xffffffa8;
  }
                    /* WARNING: Could not recover jumptable at 0x0e041f28. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar1 = (*UNRECOVERED_JUMPTABLE)(*param_1,param_1[1],0);
  return uVar1;
}

