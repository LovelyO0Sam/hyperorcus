
uint FUN_0e0b5d00(int param_1)

{
  int iVar1;
  
  iVar1 = (uint)*(byte *)(param_1 + 10) * 0x24 + DAT_0e0b5d1c;
  return (uint)(param_1 - *(int *)(iVar1 + 0x20)) / (*(byte *)(iVar1 + 0x14) + 0x1b & 0xfffffffc);
}

