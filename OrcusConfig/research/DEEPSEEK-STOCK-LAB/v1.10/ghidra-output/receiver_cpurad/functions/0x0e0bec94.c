
undefined4 FUN_0e0bec94(uint *param_1,uint *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint extraout_r2;
  uint extraout_r2_00;
  uint uVar2;
  uint extraout_r2_01;
  uint extraout_r3;
  uint uVar3;
  uint uVar4;
  
  uVar3 = 1;
  do {
    if (*param_2 == 0) {
      return 0;
    }
    iVar1 = FUN_0e0bec82(*param_2,(uVar3 | 0xffffff80) & 0xff);
    uVar2 = extraout_r2;
    uVar4 = extraout_r3;
    if (iVar1 != 0) {
      uVar4 = *param_1;
      iVar1 = FUN_0e0bec82(uVar4,extraout_r2);
      if (iVar1 == 0) {
        return 0xffffffea;
      }
      uVar2 = 1 << ((extraout_r2_00 & 0xffffff7f) + 0x10 & 0xff);
      *param_1 = uVar4 & ~uVar2;
      uVar4 = *param_2 & ~uVar2;
      *param_2 = uVar4;
    }
    iVar1 = FUN_0e0bec82(*param_2,uVar3 & 0xff,uVar2,uVar4,param_4);
    if (iVar1 != 0) {
      iVar1 = FUN_0e0bec82(*param_1,uVar3 & 0xff);
      if (iVar1 == 0) {
        return 0xffffffea;
      }
      uVar2 = 1 << (uVar3 & 0xff);
      *param_1 = extraout_r2_01 & ~uVar2;
      *param_2 = *param_2 & ~uVar2;
    }
    uVar3 = uVar3 + 1;
  } while (uVar3 != 0x10);
  return 0;
}

