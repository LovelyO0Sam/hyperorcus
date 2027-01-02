
void FUN_0e075918(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  
  *(int *)(DAT_0e075948 + 8) = param_1;
  *DAT_0e07594c = *(undefined4 *)(param_1 + 0x80);
  setProcStackPointerLimit(*(undefined4 *)(param_1 + 0x70));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(param_2);
  }
  (*DAT_0e075950)(0);
  (*DAT_0e075954)(param_3,0,0,0);
  return;
}

