
int FUN_0e0852e6(int param_1)

{
  uint uVar1;
  
  uVar1 = *(uint *)(param_1 + 0x10);
  if (uVar1 <= *(uint *)(param_1 + 0xc)) {
    uVar1 = uVar1 + *(int *)(param_1 + 8);
  }
  return (uVar1 - 1) - *(uint *)(param_1 + 0xc);
}

