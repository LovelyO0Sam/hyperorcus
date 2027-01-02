
undefined4 FUN_0e0b1e50(void)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = FUN_0e0b17a8(DAT_0e0b1e74);
  if (iVar1 == 0) {
    uVar2 = 3;
  }
  else {
    (*DAT_0e0b1e78)();
    *DAT_0e0b1e7c = 0;
    *DAT_0e0b1e80 = 0;
    thunk_FUN_0e0bd0a4();
    uVar2 = 1;
  }
  return uVar2;
}

