
undefined4 FUN_0e06dbd8(byte param_1,undefined4 param_2,int param_3,undefined4 param_4)

{
  int *piVar1;
  int *piVar2;
  int iVar3;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  byte *pbVar4;
  
  iVar3 = FUN_0e0804d4(DAT_0e06dc48);
  if ((iVar3 != 0) && (iVar3 = FUN_0e0804d4(DAT_0e06dc4c), piVar1 = DAT_0e06dc50, iVar3 != 0)) {
    FUN_0e0804da(DAT_0e06dc4c,0);
    FUN_0e080496(7);
    pbVar4 = (byte *)*piVar1;
    *pbVar4 = param_1 & 0x7f;
    piVar2 = DAT_0e06dc54;
    FUN_0e0886b6(*piVar1 + 1,extraout_r1,param_3,pbVar4,param_4);
    iVar3 = FUN_0e06daa0(*piVar1,param_3 + 1U & 0xff,*piVar2);
    if (iVar3 != 0) {
      FUN_0e088668(param_2,*piVar2 + 1,param_3);
      FUN_0e08047e(7,1);
      FUN_0e0804da(DAT_0e06dc4c);
      return extraout_r1_00;
    }
  }
  return 0;
}

