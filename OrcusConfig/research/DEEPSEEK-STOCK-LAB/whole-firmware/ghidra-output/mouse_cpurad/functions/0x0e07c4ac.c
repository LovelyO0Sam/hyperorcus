
void FUN_0e07c4ac(int param_1,int param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e07c8dc(param_2);
  if (((*(int *)(DAT_0e07c4f4 + param_1 * 0xc + 4) != iVar1) &&
      (*(int *)(DAT_0e07c4f4 + param_1 * 0xc) != iVar1)) && (iVar1 = FUN_0e0851ec(), iVar1 != 0)) {
    FUN_0e07c8d4();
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

