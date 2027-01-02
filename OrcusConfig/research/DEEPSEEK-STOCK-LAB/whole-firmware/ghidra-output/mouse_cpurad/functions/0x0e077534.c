
uint FUN_0e077534(undefined4 param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  uVar3 = DAT_0e077584;
  uVar2 = DAT_0e07757c;
  if (param_2 == 0) {
    for (uVar2 = DAT_0e077580; uVar2 < uVar3; uVar2 = uVar2 + 0x18) {
      iVar1 = FUN_0e0682dc(param_1,**(undefined4 **)(uVar2 + 4));
      if (iVar1 == 0) {
        return uVar2;
      }
    }
  }
  else if (param_2 == 1) {
    for (uVar3 = DAT_0e077578; uVar3 < uVar2; uVar3 = uVar3 + 0x18) {
      iVar1 = FUN_0e0682dc(param_1,**(undefined4 **)(uVar3 + 4));
      if (iVar1 == 0) {
        return uVar3;
      }
    }
  }
  return 0;
}

