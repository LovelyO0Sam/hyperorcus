
void FUN_0e075940(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  
  *(int *)(DAT_0e075970 + 8) = param_1;
  *DAT_0e075974 = *(undefined4 *)(param_1 + 0x80);
  setProcStackPointerLimit(*(undefined4 *)(param_1 + 0x70));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(param_2);
  }
  (*DAT_0e075978)(0);
                    /* WARNING: Could not recover jumptable at 0x0e07596e. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_0e07597c)(param_3,0,0,0);
  return;
}

