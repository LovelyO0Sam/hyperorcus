
void FUN_0e03cf80(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  
  *(int *)(DAT_0e03cfb0 + 8) = param_1;
  *DAT_0e03cfb4 = *(undefined4 *)(param_1 + 0x80);
  setProcStackPointerLimit(*(undefined4 *)(param_1 + 0x70));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(param_2);
  }
  (*DAT_0e03cfb8)(0);
  (*DAT_0e03cfbc)(param_3,0,0,0);
  return;
}

