
int FUN_0e08157e(int param_1)

{
  uint uVar1;
  
  uVar1 = *(uint *)(param_1 + 0xc);
  return uVar1 * ((*(int *)(param_1 + 0x10) + (uVar1 - 1)) / uVar1);
}

