
undefined4 FUN_0e0bae80(undefined4 param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = DAT_0e0baeac;
  iVar3 = 6;
  do {
    iVar2 = FUN_0e0bdaf0(uVar1,param_1,param_2);
    if (param_2 <= iVar2) {
      return 0;
    }
    FUN_0e0c24d6(1);
    iVar3 = iVar3 + -1;
  } while (iVar3 != 0);
  return 2;
}

