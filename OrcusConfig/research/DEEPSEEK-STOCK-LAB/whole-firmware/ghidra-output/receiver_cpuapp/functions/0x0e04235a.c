
undefined4 FUN_0e04235a(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = FUN_0e04233e(param_1,param_2,param_4);
  if (iVar1 == 0) {
    return 0xffffffea;
  }
                    /* WARNING: Could not recover jumptable at 0x0e04237c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar2 = (*(code *)**(undefined4 **)(*(int *)(param_1 + 0xc) + 8))
                    (*(int *)(param_1 + 0xc),*(int *)(param_1 + 4) + param_2,param_3);
  return uVar2;
}

