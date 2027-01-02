
void FUN_0e072c60(uint param_1,uint param_2,undefined2 *param_3,undefined2 *param_4)

{
  longlong lVar1;
  uint *puVar2;
  int *piVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  uint uVar8;
  undefined8 uVar9;
  
  puVar2 = DAT_0e072d50;
  if (*DAT_0e072d44 == '\0') {
    *param_3 = (short)param_1;
  }
  else {
    iVar7 = *DAT_0e072d48;
    if (iVar7 != 0) {
      lVar1 = (ulonglong)*DAT_0e072d4c * (ulonglong)param_1;
      uVar4 = (uint)lVar1;
      uVar8 = *DAT_0e072d50;
      iVar6 = uVar4 + uVar8;
      uVar9 = FUN_0e068208(iVar6,*DAT_0e072d4c * ((int)param_1 >> 0x1f) +
                                 (int)((ulonglong)lVar1 >> 0x20) +
                                 ((int)uVar8 >> 0x1f) + (uint)CARRY4(uVar4,uVar8),iVar7,0);
      param_1 = DAT_0e072d60;
      iVar5 = (int)((ulonglong)uVar9 >> 0x20);
      uVar4 = (uint)uVar9;
      if (iVar5 < (int)(uint)(uVar4 < 0x8000)) {
        if ((int)((iVar5 + 1) - (uint)(uVar4 < 0xffff8000)) < 0 ==
            (SBORROW4(iVar5,-1) != SBORROW4(iVar5 + 1,(uint)(uVar4 < 0xffff8000)))) {
          *puVar2 = iVar6 - iVar7 * uVar4;
          param_1 = (uint)(short)uVar9;
        }
        else {
          *puVar2 = 0;
        }
      }
      else {
        param_1 = 0x7fff;
        *puVar2 = 0;
      }
    }
    piVar3 = DAT_0e072d54;
    *param_3 = (short)param_1;
    puVar2 = DAT_0e072d5c;
    iVar7 = *piVar3;
    if (iVar7 != 0) {
      lVar1 = (ulonglong)*DAT_0e072d58 * (ulonglong)param_2;
      uVar8 = (uint)lVar1;
      uVar4 = *DAT_0e072d5c;
      iVar6 = uVar8 + uVar4;
      uVar9 = FUN_0e068208(iVar6,*DAT_0e072d58 * ((int)param_2 >> 0x1f) +
                                 (int)((ulonglong)lVar1 >> 0x20) +
                                 ((int)uVar4 >> 0x1f) + (uint)CARRY4(uVar8,uVar4),iVar7,0);
      param_2 = DAT_0e072d60;
      iVar5 = (int)((ulonglong)uVar9 >> 0x20);
      uVar4 = (uint)uVar9;
      if (iVar5 < (int)(uint)(uVar4 < 0x8000)) {
        if ((int)((iVar5 + 1) - (uint)(uVar4 < 0xffff8000)) < 0 ==
            (SBORROW4(iVar5,-1) != SBORROW4(iVar5 + 1,(uint)(uVar4 < 0xffff8000)))) {
          *puVar2 = iVar6 - iVar7 * uVar4;
          param_2 = (uint)(short)uVar9;
        }
        else {
          *puVar2 = 0;
        }
      }
      else {
        param_2 = 0x7fff;
        *puVar2 = 0;
      }
    }
  }
  *param_4 = (short)param_2;
  return;
}

