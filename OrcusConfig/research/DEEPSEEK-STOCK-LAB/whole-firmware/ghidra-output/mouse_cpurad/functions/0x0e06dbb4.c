
undefined4 FUN_0e06dbb4(byte param_1,undefined4 param_2,int param_3,undefined4 param_4)

{
  int *piVar1;
  int *piVar2;
  int iVar3;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  byte *pbVar4;
  
  iVar3 = FUN_0e080468(DAT_0e06dc24);
  if ((iVar3 != 0) && (iVar3 = FUN_0e080468(DAT_0e06dc28), piVar1 = DAT_0e06dc2c, iVar3 != 0)) {
    FUN_0e08046e(DAT_0e06dc28,0);
    FUN_0e08042a(7);
    pbVar4 = (byte *)*piVar1;
    *pbVar4 = param_1 & 0x7f;
    piVar2 = DAT_0e06dc30;
    FUN_0e08864a(*piVar1 + 1,extraout_r1,param_3,pbVar4,param_4);
    iVar3 = FUN_0e06da7c(*piVar1,param_3 + 1U & 0xff,*piVar2);
    if (iVar3 != 0) {
      FUN_0e0885fc(param_2,*piVar2 + 1,param_3);
      FUN_0e080412(7,1);
      FUN_0e08046e(DAT_0e06dc28);
      return extraout_r1_00;
    }
  }
  return 0;
}

