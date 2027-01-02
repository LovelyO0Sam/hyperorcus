
int FUN_0e0817c6(int param_1)

{
  int iVar1;
  
  FUN_0e07e158();
  FUN_0e08168c(param_1);
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
      iVar1 = -0x78;
    }
    else {
      iVar1 = FUN_0e082cf6(*(undefined4 *)(param_1 + 0x18));
      if (iVar1 == 0) {
        iVar1 = FUN_0e081ae0(param_1);
        if (iVar1 == 0) {
          *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 2;
        }
        else {
          FUN_0e082d48(*(undefined4 *)(param_1 + 0x18));
        }
      }
    }
  }
  else {
    iVar1 = -1;
  }
  thunk_FUN_0e07d684(param_1 + 4);
  FUN_0e07e180();
  return iVar1;
}

