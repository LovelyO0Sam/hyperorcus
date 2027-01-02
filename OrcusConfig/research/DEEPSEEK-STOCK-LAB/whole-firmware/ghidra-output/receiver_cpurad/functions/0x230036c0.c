
void FUN_230036c0(void)

{
  int iVar1;
  
  iVar1 = DAT_230036f8;
  if (*(int *)(DAT_230036f8 + 0x148) != 0) {
    *(undefined4 *)(DAT_230036f8 + 0x148) = 0;
    FUN_23002360();
  }
  if (*(int *)(iVar1 + 0x14c) != 0) {
    *(undefined4 *)(iVar1 + 0x14c) = 0;
    FUN_230034cc();
    *(undefined4 *)(iVar1 + 0x540) = 0;
  }
  if (*(int *)(iVar1 + 0x144) != 0) {
    *(undefined4 *)(iVar1 + 0x144) = 0;
  }
  return;
}

