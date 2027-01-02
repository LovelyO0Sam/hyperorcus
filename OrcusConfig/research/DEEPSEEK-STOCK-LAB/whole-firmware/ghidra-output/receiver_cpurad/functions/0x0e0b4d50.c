
void FUN_0e0b4d50(int param_1)

{
  int iVar1;
  uint *puVar2;
  
  iVar1 = *(int *)(param_1 + 0x10);
  puVar2 = (uint *)(iVar1 + 0xc4);
  *puVar2 = *puVar2 | 0x80000000;
  FUN_0e0c22d8(DAT_0e0b4d70,iVar1 + 0x58);
  return;
}

