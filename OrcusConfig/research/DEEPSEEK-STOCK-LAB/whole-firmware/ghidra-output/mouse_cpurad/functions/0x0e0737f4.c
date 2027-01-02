
void FUN_0e0737f4(int param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = FUN_0e06ffc8();
  if (iVar1 == 1) {
    FUN_0e06d678();
  }
  if (param_1 == 4) {
    iVar2 = DAT_0e073864 + -0xb0;
    iVar1 = DAT_0e073864;
  }
  else {
    if ((param_1 == 8) || (param_1 == 2)) {
      *DAT_0e073868 = *DAT_0e073868 | 4;
      FUN_0e073588();
      return;
    }
    if (param_1 != 0x20) {
      return;
    }
    *DAT_0e073868 = *DAT_0e073868 | 8;
    iVar2 = DAT_0e07386c + -0x110;
    iVar1 = DAT_0e07386c;
  }
  FUN_0e07db68(iVar2,iVar1,0x61b,0);
  return;
}

