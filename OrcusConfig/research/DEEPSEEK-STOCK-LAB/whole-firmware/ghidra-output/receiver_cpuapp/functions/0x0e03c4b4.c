
void FUN_0e03c4b4(int param_1)

{
  int iVar1;
  uint *puVar2;
  
  iVar1 = *(int *)(param_1 + 0x10);
  puVar2 = (uint *)(iVar1 + 0xc4);
  *puVar2 = *puVar2 | 0x80000000;
  FUN_0e042bf0(DAT_0e03c4d4,iVar1 + 0x58);
  return;
}

