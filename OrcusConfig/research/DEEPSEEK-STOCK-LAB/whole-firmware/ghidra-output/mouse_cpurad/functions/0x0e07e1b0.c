
void FUN_0e07e1b0(void)

{
  int iVar1;
  int iVar2;
  
  iVar1 = DAT_0e07e1bc;
  iVar2 = DAT_0e07e1bc + 0x1c;
  *(int *)(DAT_0e07e1bc + 0x1c) = iVar2;
  *(int *)(iVar1 + 0x20) = iVar2;
  return;
}

