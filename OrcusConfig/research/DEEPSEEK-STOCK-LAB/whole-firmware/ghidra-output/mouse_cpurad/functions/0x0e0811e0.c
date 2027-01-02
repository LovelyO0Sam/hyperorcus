
uint FUN_0e0811e0(int param_1)

{
  uint uVar1;
  
  uVar1 = 0;
  if (*(uint **)(param_1 + 0x24) != (uint *)0x0) {
    uVar1 = **(uint **)(param_1 + 0x24) & 1;
  }
  return uVar1;
}

