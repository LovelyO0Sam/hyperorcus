
undefined4 FUN_0e072a8c(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == 4) {
    uVar1 = 0;
    if (*(code **)(DAT_0e072aa0 + 0x4f) != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e072a98. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      uVar1 = (**(code **)(DAT_0e072aa0 + 0x4f))();
      return uVar1;
    }
  }
  else {
    uVar1 = 2;
  }
  return uVar1;
}

