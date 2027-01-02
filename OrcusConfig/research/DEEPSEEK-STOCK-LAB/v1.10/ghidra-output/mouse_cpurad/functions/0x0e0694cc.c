
undefined4 FUN_0e0694cc(int *param_1)

{
  undefined4 uVar1;
  
  if (*(char *)((int)param_1 + 5) == '\0') {
    return 0xffffff7a;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0694d8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  uVar1 = (*(code *)**(undefined4 **)(*param_1 + 8))(*param_1,DAT_0e0694e0);
  return uVar1;
}

