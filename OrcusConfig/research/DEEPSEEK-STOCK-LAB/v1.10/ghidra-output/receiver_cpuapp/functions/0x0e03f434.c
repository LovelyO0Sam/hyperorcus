
int FUN_0e03f434(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  
  puVar1 = DAT_0e03f474;
  FUN_0e042bb8(DAT_0e03f47c,DAT_0e03f478,param_3,param_4,param_4);
  iVar2 = FUN_0e041850(*puVar1);
  if ((iVar2 < 0) && (iVar2 != -0x78)) {
    uVar3 = 5;
  }
  else {
    iVar2 = FUN_0e04186c(*puVar1,DAT_0e03f480,puVar1[1]);
    if (-1 < iVar2) {
      return iVar2;
    }
    uVar3 = 6;
  }
  FUN_0e042964(uVar3,iVar2,0);
  return iVar2;
}

