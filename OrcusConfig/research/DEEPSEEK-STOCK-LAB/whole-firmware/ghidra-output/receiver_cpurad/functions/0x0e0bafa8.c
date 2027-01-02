
int FUN_0e0bafa8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  
  puVar1 = DAT_0e0bafe8;
  FUN_0e0c2282(DAT_0e0baff0,DAT_0e0bafec,param_3,param_4,param_4);
  iVar2 = FUN_0e0bdaac(*puVar1);
  if ((iVar2 < 0) && (iVar2 != -0x78)) {
    uVar3 = 5;
  }
  else {
    iVar2 = FUN_0e0bdac8(*puVar1,DAT_0e0baff4,puVar1[1]);
    if (-1 < iVar2) {
      return iVar2;
    }
    uVar3 = 6;
  }
  FUN_0e0c1dce(uVar3,iVar2,0);
  return iVar2;
}

