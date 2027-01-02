
undefined4 FUN_0e083544(int param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar3 = 0x2711;
  iVar2 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  while (-1 < *(int *)(iVar2 + 0x10)) {
    thunk_FUN_0e085394(1);
    iVar3 = iVar3 + -1;
    if (iVar3 == 0) {
      return 0xfffffffb;
    }
  }
  iVar3 = 0x2711;
  *(undefined4 *)(iVar2 + 0x10) = 1;
  while( true ) {
    iVar3 = iVar3 + -1;
    if (iVar3 == 0) {
      return 0xfffffffb;
    }
    thunk_FUN_0e085394(1);
    iVar1 = FUN_0e077f50(param_1);
    if (iVar1 != 0) break;
    if ((-1 < *(int *)(iVar2 + 0x10) << 0x1f) || (*(int *)(iVar2 + 0x10) << 2 < 0)) {
      *(uint *)(iVar2 + 0x10) = *(uint *)(iVar2 + 0x10) & 0xfffffffe;
      return 0;
    }
  }
  return 0xfffffffb;
}

