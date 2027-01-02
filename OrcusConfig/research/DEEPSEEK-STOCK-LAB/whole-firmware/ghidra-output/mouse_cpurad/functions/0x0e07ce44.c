
int FUN_0e07ce44(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  
  puVar1 = DAT_0e07ce84;
  FUN_0e0858fe(DAT_0e07ce8c,DAT_0e07ce88,param_3,param_4,param_4);
  iVar2 = FUN_0e080c7c(*puVar1);
  if ((iVar2 < 0) && (iVar2 != -0x78)) {
    uVar3 = 5;
  }
  else {
    iVar2 = FUN_0e080c98(*puVar1,DAT_0e07ce90,puVar1[1]);
    if (-1 < iVar2) {
      return iVar2;
    }
    uVar3 = 6;
  }
  FUN_0e08529c(uVar3,iVar2,0);
  return iVar2;
}

