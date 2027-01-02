
undefined4 FUN_0e0b1e84(void)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = FUN_0e0b17a8(DAT_0e0b1ec0);
  if (iVar1 == 0) {
    uVar2 = 3;
  }
  else {
    (*DAT_0e0b1ec4)();
    *(undefined4 *)(DAT_0e0b1ec8 + 0xa4) = 1;
    thunk_FUN_0e0b4914();
    FUN_0e0b1800();
    *DAT_0e0b1ecc = 0;
    *DAT_0e0b1ed0 = 0;
    thunk_FUN_0e0bd0a4();
    FUN_0e0b17be(DAT_0e0b1ec0,0);
    uVar2 = 1;
  }
  return uVar2;
}

