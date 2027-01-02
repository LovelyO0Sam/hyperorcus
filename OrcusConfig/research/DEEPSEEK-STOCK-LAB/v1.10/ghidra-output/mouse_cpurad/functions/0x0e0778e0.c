
undefined4 FUN_0e0778e0(int param_1)

{
  int iVar1;
  
  iVar1 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  *(uint *)(iVar1 + 0xe00) = *(uint *)(iVar1 + 0xe00) | 2;
  iVar1 = DAT_0e077904;
  *(undefined4 *)(DAT_0e077904 + 0xc80) = 0x87;
  *(undefined4 *)(iVar1 + 0xc84) = 0x87;
  *(undefined4 *)(iVar1 + 4) = 1;
  return 0;
}

