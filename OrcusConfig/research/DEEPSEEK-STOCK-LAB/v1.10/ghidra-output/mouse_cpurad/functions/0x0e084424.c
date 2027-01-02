
uint FUN_0e084424(int param_1)

{
  uint uVar1;
  uint *puVar2;
  uint uVar3;
  
  puVar2 = (uint *)(param_1 + -8);
  *puVar2 = *puVar2 | 0x200;
  uVar3 = *puVar2;
  *puVar2 = uVar3 & 0xfffffeff;
  *(uint *)(param_1 + -4) = uVar3;
  uVar1 = 0;
  if ((uVar3 & 0xff) != 0) {
    uVar1 = 0x1fU - LZCOUNT(uVar3 & 0xff) & 0xff;
  }
  return uVar1;
}

