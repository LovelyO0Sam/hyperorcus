
int FUN_0e0be918(int param_1)

{
  int iVar1;
  
  FUN_0e0bc0b0();
  FUN_0e0be7de(param_1);
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
      iVar1 = -0x78;
    }
    else {
      iVar1 = FUN_0e0bfe48(*(undefined4 *)(param_1 + 0x18));
      if (iVar1 == 0) {
        iVar1 = FUN_0e0bec32(param_1);
        if (iVar1 == 0) {
          *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 2;
        }
        else {
          FUN_0e0bfe9a(*(undefined4 *)(param_1 + 0x18));
        }
      }
    }
  }
  else {
    iVar1 = -1;
  }
  thunk_FUN_0e0bb5dc(param_1 + 4);
  FUN_0e0bc0d8();
  return iVar1;
}

