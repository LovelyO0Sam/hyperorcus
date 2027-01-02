
uint FUN_0e080d16(int param_1,undefined4 param_2,undefined4 param_3,uint param_4)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  undefined4 *puVar5;
  
  puVar5 = *(undefined4 **)(param_1 + 0x10);
  uVar1 = *(undefined4 *)(param_1 + 4);
  if ((int)puVar5[0xf] < 5) {
    if (puVar5[0xf] == 4) {
      uVar4 = param_4;
    }
    else {
      uVar4 = 0xfffffff0;
    }
  }
  else if (param_4 == 0) {
    uVar4 = 0xffffffc3;
  }
  else {
    iVar2 = FUN_0e07d55c(puVar5 + 2,puVar5,0x20,0);
    if (iVar2 < 0) {
      uVar4 = 0xffffff97;
    }
    else {
      uVar4 = FUN_0e080ee2(*puVar5,param_3,param_4 & 0xffff);
      FUN_0e07d64c(puVar5 + 2);
      if (-1 < (int)uVar4) {
        if (uVar4 < param_4) {
          return 0xffffffb3;
        }
        uVar3 = FUN_0e080d2e(uVar1);
        if (uVar3 != 0) {
          return uVar3;
        }
      }
    }
  }
  return uVar4;
}

