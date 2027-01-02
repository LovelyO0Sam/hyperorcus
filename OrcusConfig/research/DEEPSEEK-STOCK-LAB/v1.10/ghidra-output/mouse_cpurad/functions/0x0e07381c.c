
void FUN_0e07381c(int param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = FUN_0e06fff0();
  if (iVar1 == 1) {
    FUN_0e06d69c();
  }
  if (param_1 == 4) {
    iVar2 = DAT_0e07388c + -0xb0;
    iVar1 = DAT_0e07388c;
  }
  else {
    if ((param_1 == 8) || (param_1 == 2)) {
      *DAT_0e073890 = *DAT_0e073890 | 4;
      FUN_0e07dba0(DAT_0e0735c0 + -0xe0,DAT_0e0735c0,0x493e,0);
      return;
    }
    if (param_1 != 0x20) {
      return;
    }
    *DAT_0e073890 = *DAT_0e073890 | 8;
    iVar2 = DAT_0e073894 + -0x110;
    iVar1 = DAT_0e073894;
  }
  FUN_0e07dba0(iVar2,iVar1,0x61b,0);
  return;
}

