
uint FUN_0e0be1f6(undefined4 param_1,undefined4 *param_2,undefined4 param_3,uint param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  if ((int)param_2[0xf] < 5) {
    if (param_2[0xf] == 4) {
      uVar3 = param_4;
    }
    else {
      uVar3 = 0xfffffff0;
    }
  }
  else if (param_4 == 0) {
    uVar3 = 0xffffffc3;
  }
  else {
    iVar1 = FUN_0e0bb4ec(param_2 + 2,param_2,0x20,0);
    if (iVar1 < 0) {
      uVar3 = 0xffffff97;
    }
    else {
      uVar3 = FUN_0e0be32c(*param_2,param_3,param_4 & 0xffff);
      FUN_0e0bb5dc(param_2 + 2);
      if (-1 < (int)uVar3) {
        if (uVar3 < param_4) {
          return 0xffffffb3;
        }
        uVar2 = FUN_0e0be178(param_1);
        if (uVar2 != 0) {
          return uVar2;
        }
      }
    }
  }
  return uVar3;
}

