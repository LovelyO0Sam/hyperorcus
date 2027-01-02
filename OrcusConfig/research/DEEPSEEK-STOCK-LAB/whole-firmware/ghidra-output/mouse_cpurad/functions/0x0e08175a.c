
int FUN_0e08175a(int param_1)

{
  int iVar1;
  
  FUN_0e07e120();
  FUN_0e081620(param_1);
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
      iVar1 = -0x78;
    }
    else {
      iVar1 = FUN_0e082c8a(*(undefined4 *)(param_1 + 0x18));
      if (iVar1 == 0) {
        iVar1 = FUN_0e081a74(param_1);
        if (iVar1 == 0) {
          *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 2;
        }
        else {
          FUN_0e082cdc(*(undefined4 *)(param_1 + 0x18));
        }
      }
    }
  }
  else {
    iVar1 = -1;
  }
  thunk_FUN_0e07d64c(param_1 + 4);
  FUN_0e07e148();
  return iVar1;
}

