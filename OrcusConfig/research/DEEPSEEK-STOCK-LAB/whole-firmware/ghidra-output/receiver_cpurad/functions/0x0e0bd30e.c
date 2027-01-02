
int FUN_0e0bd30e(int *param_1,uint param_2,uint param_3,undefined4 param_4)

{
  undefined4 extraout_r2;
  uint uVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  undefined8 uVar7;
  
  uVar6 = param_2 - 1 & param_2;
  iVar4 = *param_1;
  if (uVar6 == 0) {
    if (param_2 < 5) {
      iVar4 = *param_1;
      if ((param_3 != 0) && (param_3 >> 3 < *(uint *)(iVar4 + 8))) {
        uVar6 = param_3 + 0xb >> 3;
        iVar3 = FUN_0e0bd168(iVar4,uVar6);
        if (iVar3 != 0) {
          uVar7 = FUN_0e0bd0bc(iVar4,iVar3);
          if (uVar6 < (uint)uVar7) {
            FUN_0e0bd202(iVar4,(int)((ulonglong)uVar7 >> 0x20),iVar3 + uVar6);
            FUN_0e0bd0c6(iVar4,extraout_r2);
          }
          iVar4 = iVar4 + iVar3 * 8;
          *(ushort *)(iVar4 + 2) = *(ushort *)(iVar4 + 2) | 1;
          return iVar4 + 4;
        }
      }
      return 0;
    }
    uVar1 = 4;
    uVar2 = 0;
  }
  else {
    uVar2 = -param_2 & param_2;
    uVar1 = uVar2;
    if (3 < uVar2) {
      uVar1 = 4;
    }
    param_2 = uVar6;
  }
  if (((param_3 == 0) || (*(uint *)(iVar4 + 8) <= param_3 >> 3)) ||
     (uVar6 = FUN_0e0bd168(iVar4,(param_3 + 0xb + param_2) - uVar1 >> 3,uVar1,*(uint *)(iVar4 + 8),
                           param_4), uVar6 == 0)) {
    iVar3 = 0;
  }
  else {
    iVar3 = param_2 * ((uVar2 + uVar6 * 8 + iVar4 + param_2 + 3) / param_2) - uVar2;
    uVar1 = (iVar3 + -4) - iVar4;
    uVar5 = uVar1 >> 3;
    uVar2 = (int)((param_3 + iVar3 + 7 & 0xfffffff8) - iVar4) >> 3;
    if (uVar6 < uVar1 >> 3) {
      FUN_0e0bd202(iVar4,uVar6,uVar5);
      FUN_0e0bd0c6(iVar4,uVar6);
    }
    uVar7 = FUN_0e0bd0bc(iVar4,uVar5);
    if (uVar2 < (int)uVar7 + uVar5) {
      FUN_0e0bd202(iVar4,(int)((ulonglong)uVar7 >> 0x20),uVar2);
      FUN_0e0bd0c6(iVar4,uVar2);
    }
    iVar4 = iVar4 + uVar5 * 8;
    *(ushort *)(iVar4 + 2) = *(ushort *)(iVar4 + 2) | 1;
  }
  return iVar3;
}

