
undefined4 FUN_0e06951c(void)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  
  piVar1 = DAT_0e069564;
  if (*DAT_0e069564 == 1) {
    uVar3 = 0xff;
  }
  else {
    iVar2 = FUN_0e08539e(DAT_0e069568);
    uVar3 = 0;
    if (iVar2 != 0) {
      FUN_0e0694cc(DAT_0e06956c);
      iVar2 = DAT_0e069570;
      *(undefined4 *)(DAT_0e069570 + 4) = 8;
      iVar4 = 0xc;
      *(undefined2 *)(iVar2 + 0x10) = 0xc;
      if (*piVar1 == 0) {
        iVar4 = *piVar1;
        *piVar1 = 1;
      }
      uVar3 = FUN_0e0802e0(DAT_0e069568,DAT_0e069570,iVar4);
      return uVar3;
    }
  }
  return uVar3;
}

