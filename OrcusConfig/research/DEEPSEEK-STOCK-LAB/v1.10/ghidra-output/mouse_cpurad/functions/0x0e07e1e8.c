
void FUN_0e07e1e8(void)

{
  int iVar1;
  int iVar2;
  
  iVar1 = DAT_0e07e1f4;
  iVar2 = DAT_0e07e1f4 + 0x1c;
  *(int *)(DAT_0e07e1f4 + 0x1c) = iVar2;
  *(int *)(iVar1 + 0x20) = iVar2;
  return;
}

