
uint FUN_0e080282(int param_1)

{
  uint uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    if (*(uint *)(param_1 + 0x38) < 0x10000) {
      return *(uint *)(param_1 + 0x38) & 0xffff;
    }
    uVar1 = 0xffff;
  }
  return uVar1;
}

