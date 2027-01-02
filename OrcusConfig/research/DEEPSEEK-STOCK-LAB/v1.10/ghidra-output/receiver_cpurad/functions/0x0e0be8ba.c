
int FUN_0e0be8ba(int param_1)

{
  int iVar1;
  
  FUN_0e0bc0b0();
  FUN_0e0be7de(param_1);
  if (*(int *)(param_1 + 0x18) != 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
      iVar1 = -0x78;
      goto LAB_0e0be8d0;
    }
    iVar1 = FUN_0e0c1e22();
    if (iVar1 != 0) {
      iVar1 = FUN_0e0b6e78(param_1);
      if (iVar1 == 0) {
        FUN_0e0c2814(param_1 + 0x28,0);
        *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 1;
      }
      goto LAB_0e0be8d0;
    }
  }
  iVar1 = -0x13;
LAB_0e0be8d0:
  thunk_FUN_0e0bb5dc(param_1 + 4);
  FUN_0e0bc0d8();
  return iVar1;
}

