
void FUN_0e03cd00(void)

{
  int iVar1;
  
  iVar1 = DAT_0e03cd1c;
  *(uint *)(DAT_0e03cd1c + 0x14) = *(uint *)(DAT_0e03cd1c + 0x14) | 0x10;
  *(uint *)(iVar1 + 0x14) = *(uint *)(iVar1 + 0x14) | 0x400;
  *(uint *)(iVar1 + 0x14) = *(uint *)(iVar1 + 0x14) & 0xfffffff7;
  return;
}

