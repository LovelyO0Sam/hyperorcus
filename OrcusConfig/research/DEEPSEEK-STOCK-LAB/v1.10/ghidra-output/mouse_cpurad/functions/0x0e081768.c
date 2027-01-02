
int FUN_0e081768(int param_1)

{
  int iVar1;
  
  FUN_0e07e158();
  FUN_0e08168c(param_1);
  if (*(int *)(param_1 + 0x18) != 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
      iVar1 = -0x78;
      goto LAB_0e08177e;
    }
    iVar1 = FUN_0e08540a();
    if (iVar1 != 0) {
      iVar1 = FUN_0e07752c(param_1);
      if (iVar1 == 0) {
        FUN_0e0886b6(param_1 + 0x28,0);
        *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 1;
      }
      goto LAB_0e08177e;
    }
  }
  iVar1 = -0x13;
LAB_0e08177e:
  thunk_FUN_0e07d684(param_1 + 4);
  FUN_0e07e180();
  return iVar1;
}

