
void FUN_0e0845ca(int param_1)

{
  if (*(code **)(param_1 + -4) == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0845d4. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(param_1 + -4))(param_1 + -0x20,0);
  return;
}

