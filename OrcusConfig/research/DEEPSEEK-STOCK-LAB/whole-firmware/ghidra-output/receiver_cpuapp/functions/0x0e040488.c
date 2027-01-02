
void FUN_0e040488(void)

{
  int iVar1;
  int iVar2;
  
  iVar1 = DAT_0e040494;
  iVar2 = DAT_0e040494 + 0x18;
  *(int *)(DAT_0e040494 + 0x18) = iVar2;
  *(int *)(iVar1 + 0x1c) = iVar2;
  return;
}

