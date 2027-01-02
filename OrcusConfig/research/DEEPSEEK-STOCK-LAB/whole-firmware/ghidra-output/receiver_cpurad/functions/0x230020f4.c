
void FUN_230020f4(int param_1)

{
  if (param_1 == 0) {
    FUN_23003774(0,DAT_23002110 + 1,*DAT_23002110);
    if (*(code **)(DAT_23002114 + 0x34) != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x2300210c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (**(code **)(DAT_23002114 + 0x34))();
      return;
    }
  }
  return;
}

