
undefined4 FUN_0e0b46b8(void)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = DAT_0e0b46e8;
  if (*DAT_0e0b46e4 == '\0') {
    uVar2 = 2;
  }
  else {
    if (*(int *)(DAT_0e0b46e8 + 8) == 0) {
      uVar2 = *DAT_0e0b46ec;
      *DAT_0e0b46ec = 1;
      FUN_0e0bb6e0(iVar1,uVar2);
    }
    uVar2 = 1;
  }
  return uVar2;
}

