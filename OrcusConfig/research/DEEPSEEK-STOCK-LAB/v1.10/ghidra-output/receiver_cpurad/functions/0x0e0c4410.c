
void FUN_0e0c4410(int param_1)

{
  if (param_1 == 0) {
    FUN_0e0c5a90(0,DAT_0e0c442c + 1,*DAT_0e0c442c);
    if (*(code **)(DAT_0e0c4430 + 0x34) != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0c4428. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (**(code **)(DAT_0e0c4430 + 0x34))();
      return;
    }
  }
  return;
}

