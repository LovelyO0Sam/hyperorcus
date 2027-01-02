
void FUN_0e081a4e(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar1 = FUN_0e08207e();
  if (iVar1 != 0) {
    UNRECOVERED_JUMPTABLE = (code *)**(undefined4 **)(*(int *)(iVar1 + 4) + 8);
    if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e081a6a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*UNRECOVERED_JUMPTABLE)(*(int *)(iVar1 + 4),param_2,param_3);
      return;
    }
  }
  return;
}

