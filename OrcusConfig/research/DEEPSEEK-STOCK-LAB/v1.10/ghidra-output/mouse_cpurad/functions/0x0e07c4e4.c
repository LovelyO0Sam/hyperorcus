
void FUN_0e07c4e4(int param_1,int param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e07c914(param_2);
  if (((*(int *)(DAT_0e07c52c + param_1 * 0xc + 4) != iVar1) &&
      (*(int *)(DAT_0e07c52c + param_1 * 0xc) != iVar1)) && (iVar1 = FUN_0e085258(), iVar1 != 0)) {
    FUN_0e07c90c();
  }
  if (param_2 + 0xacfd4000U < 0x1065) {
    iVar1 = 0x100;
  }
  else {
    iVar1 = 0x80;
  }
  *(undefined4 *)(iVar1 + param_2) = 0;
  return;
}

