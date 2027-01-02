
int FUN_0e0816fc(int param_1)

{
  int iVar1;
  
  FUN_0e07e120();
  FUN_0e081620(param_1);
  if (*(int *)(param_1 + 0x18) != 0) {
    if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
      iVar1 = -0x78;
      goto LAB_0e081712;
    }
    iVar1 = FUN_0e08539e();
    if (iVar1 != 0) {
      iVar1 = FUN_0e077504(param_1);
      if (iVar1 == 0) {
        FUN_0e08864a(param_1 + 0x28,0);
        *(byte *)(param_1 + 0x70) = *(byte *)(param_1 + 0x70) | 1;
      }
      goto LAB_0e081712;
    }
  }
  iVar1 = -0x13;
LAB_0e081712:
  thunk_FUN_0e07d64c(param_1 + 4);
  FUN_0e07e148();
  return iVar1;
}

