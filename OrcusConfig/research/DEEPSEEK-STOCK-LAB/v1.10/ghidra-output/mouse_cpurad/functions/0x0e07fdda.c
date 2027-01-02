
uint FUN_0e07fdda(uint param_1,uint param_2,uint param_3,int param_4)

{
  longlong lVar1;
  longlong lVar2;
  longlong lVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  undefined4 extraout_r2;
  uint uVar7;
  undefined4 extraout_r3;
  uint uVar8;
  longlong lVar9;
  
  uVar7 = param_4 + param_3 * 2;
  uVar4 = (uint)((ulonglong)uVar7 * (ulonglong)param_1);
  uVar8 = (uint)((ulonglong)param_3 * (ulonglong)param_2);
  lVar9 = FUN_0e068208(uVar4 - uVar8,
                       ((uVar7 * ((int)param_1 >> 0x1f) +
                        (int)((ulonglong)uVar7 * (ulonglong)param_1 >> 0x20)) -
                       (param_3 * ((int)param_2 >> 0x1f) +
                       (int)((ulonglong)param_3 * (ulonglong)param_2 >> 0x20))) -
                       (uint)(uVar4 < uVar8),uVar7 - param_3,0,param_4);
  iVar6 = (int)((ulonglong)lVar9 >> 0x20);
  uVar7 = (uint)lVar9;
  iVar5 = FUN_0e07fdc2(uVar7,param_1,iVar6,uVar7);
  uVar4 = 0;
  if (iVar5 != 0) {
    iVar5 = FUN_0e07fdc2(param_1,param_2);
    lVar3 = CONCAT44(extraout_r2,uVar7);
    lVar2 = CONCAT44(extraout_r2,extraout_r3);
    if (iVar5 == 0) {
      lVar1 = (longlong)(int)param_1 * 3;
      uVar4 = (uint)lVar1;
      iVar5 = (int)((ulonglong)lVar1 >> 0x20);
      if ((int)((iVar5 - iVar6) - (uint)(uVar4 < uVar7)) < 0 ==
          (SBORROW4(iVar5,iVar6) != SBORROW4(iVar5 - iVar6,(uint)(uVar4 < uVar7)))) {
        lVar2 = CONCAT44(extraout_r2,extraout_r3);
        if ((int)((iVar6 - iVar5) - (uint)(uVar7 < uVar4)) < 0 !=
            (SBORROW4(iVar6,iVar5) != SBORROW4(iVar6 - iVar5,(uint)(uVar7 < uVar4)))) {
          if ((int)param_1 < 0) {
            lVar3 = lVar1;
          }
          lVar2 = lVar3;
        }
      }
      else {
        lVar2 = lVar9;
        if (0 < (int)param_1) {
          lVar2 = lVar1;
        }
      }
    }
    iVar5 = (int)((ulonglong)lVar2 >> 0x20);
    uVar4 = (uint)lVar2;
    if (iVar5 < (int)(uint)(uVar4 < 0x80000000)) {
      if ((int)((iVar5 + 1) - (uint)(uVar4 < 0x80000000)) < 0 !=
          (SBORROW4(iVar5,-1) != SBORROW4(iVar5 + 1,(uint)(uVar4 < 0x80000000)))) {
        uVar4 = 0x80000000;
      }
    }
    else {
      uVar4 = 0x7fffffff;
    }
  }
  return uVar4;
}

