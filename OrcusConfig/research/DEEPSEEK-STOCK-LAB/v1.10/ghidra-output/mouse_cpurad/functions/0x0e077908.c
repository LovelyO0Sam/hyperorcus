
void FUN_0e077908(int param_1)

{
  undefined4 *puVar1;
  int iVar2;
  
  iVar2 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  *(uint *)(iVar2 + 0xe00) = *(uint *)(iVar2 + 0xe00) & 0xfffffffd;
  puVar1 = DAT_0e07792c;
  *DAT_0e07792c = 1;
  puVar1[800] = 0;
  puVar1[0x321] = 0;
  return;
}

