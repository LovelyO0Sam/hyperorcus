
uint FUN_0e03f524(int param_1,int param_2,uint param_3,undefined4 param_4)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  
  iVar5 = param_1 * 0x18 + 0x18 + DAT_0e03f578;
  iVar2 = *(int *)(param_1 * 0x18 + DAT_0e03f578 + 0x2c);
  if (iVar2 == 1) {
    uVar1 = FUN_0e0429ae(iVar5);
    if (uVar1 <= param_3) {
      param_3 = uVar1;
    }
  }
  else {
    if (iVar2 == 2) {
      uVar6 = 0;
      uVar1 = *(uint *)(iVar5 + 0xc);
      do {
        uVar3 = *(uint *)(iVar5 + 0x10);
        if (uVar3 <= uVar1) {
          uVar3 = uVar3 + *(int *)(iVar5 + 8);
        }
        uVar4 = *(int *)(iVar5 + 8) - uVar1;
        if (param_3 <= uVar4) {
          uVar4 = param_3;
        }
        uVar3 = (uVar3 - 1) - uVar1;
        if (uVar3 <= uVar4) {
          uVar4 = uVar3;
        }
        FUN_0e042fc6(*(int *)(iVar5 + 4) + uVar1,param_2,uVar4,uVar3,param_4);
        uVar1 = uVar1 + uVar4;
        if (*(uint *)(iVar5 + 8) == uVar1) {
          uVar1 = 0;
        }
        uVar6 = uVar6 + uVar4;
        param_2 = param_2 + uVar4;
        param_3 = param_3 - uVar4;
        DataMemoryBarrier(0x1f);
        *(uint *)(iVar5 + 0xc) = uVar1;
      } while (param_3 != 0);
      return uVar6;
    }
    if ((iVar2 != 0) || (uVar1 = FUN_0e0429ae(iVar5), uVar1 < param_3)) {
      return 0;
    }
  }
  FUN_0e0429c0(iVar5,param_2,param_3);
  return param_3;
}

