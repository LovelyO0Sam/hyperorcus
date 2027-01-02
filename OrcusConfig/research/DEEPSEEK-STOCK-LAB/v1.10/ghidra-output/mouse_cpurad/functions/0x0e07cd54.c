
undefined4 FUN_0e07cd54(undefined4 param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = DAT_0e07cd80;
  iVar3 = 6;
  do {
    iVar2 = FUN_0e080d2c(uVar1,param_1,param_2);
    if (param_2 <= iVar2) {
      return 0;
    }
    FUN_0e085bc2(1);
    iVar3 = iVar3 + -1;
  } while (iVar3 != 0);
  return 2;
}

