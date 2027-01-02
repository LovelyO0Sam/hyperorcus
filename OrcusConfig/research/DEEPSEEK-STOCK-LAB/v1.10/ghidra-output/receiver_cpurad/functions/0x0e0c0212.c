
void FUN_0e0c0212(int param_1)

{
  uint uVar1;
  
  uVar1 = *(uint *)(*(int *)(param_1 + 0x10) + 0x900);
  if ((int)(uVar1 << 0xe) < 0) {
    *(uint *)(*(int *)(param_1 + 0x10) + 0x900) = uVar1 & 0x7fffffff | 0x4000000;
  }
  return;
}

