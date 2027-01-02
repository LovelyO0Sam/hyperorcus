
undefined4 FUN_0e07cd1c(undefined4 param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = DAT_0e07cd48;
  iVar3 = 6;
  do {
    iVar2 = FUN_0e080cc0(uVar1,param_1,param_2);
    if (param_2 <= iVar2) {
      return 0;
    }
    FUN_0e085b56(1);
    iVar3 = iVar3 + -1;
  } while (iVar3 != 0);
  return 2;
}

