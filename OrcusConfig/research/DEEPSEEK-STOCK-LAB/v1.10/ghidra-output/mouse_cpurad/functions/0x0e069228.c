
void FUN_0e069228(uint param_1,uint param_2,uint param_3,undefined2 *param_4,undefined2 *param_5)

{
  bool bVar1;
  longlong lVar2;
  char *pcVar3;
  undefined2 uVar4;
  uint uVar5;
  uint uVar6;
  int iVar7;
  int iVar8;
  undefined4 uVar9;
  uint uVar10;
  undefined8 uVar11;
  
  if ((param_4 != (undefined2 *)0x0) && (param_5 != (undefined2 *)0x0)) {
    if ((*DAT_0e0692cc != '\0') && (param_1 < 3)) {
      uVar9 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar9 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar10 = *DAT_0e0692d0;
      uVar6 = uVar10 + param_2;
      iVar8 = ((int)param_2 >> 0x1f) + ((int)uVar10 >> 0x1f) + (uint)CARRY4(uVar10,param_2);
      if (iVar8 < (int)(uint)(uVar6 < 0x80000000)) {
        if ((int)((iVar8 + 1) - (uint)(uVar6 < 0x80000000)) < 0 !=
            (SBORROW4(iVar8,-1) != SBORROW4(iVar8 + 1,(uint)(uVar6 < 0x80000000)))) {
          uVar6 = 0x80000000;
        }
      }
      else {
        uVar6 = 0x7fffffff;
      }
      *DAT_0e0692d0 = uVar6;
      uVar10 = *DAT_0e0692d4;
      uVar6 = uVar10 + param_3;
      iVar8 = ((int)param_3 >> 0x1f) + ((int)uVar10 >> 0x1f) + (uint)CARRY4(uVar10,param_3);
      if (iVar8 < (int)(uint)(uVar6 < 0x80000000)) {
        if ((int)((iVar8 + 1) - (uint)(uVar6 < 0x80000000)) < 0 !=
            (SBORROW4(iVar8,-1) != SBORROW4(iVar8 + 1,(uint)(uVar6 < 0x80000000)))) {
          uVar6 = 0x80000000;
        }
      }
      else {
        uVar6 = 0x7fffffff;
      }
      *DAT_0e0692d4 = uVar6;
      pcVar3 = DAT_0e0692d8;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar9);
      }
      InstructionSynchronizationBarrier(0xf);
      if (((DAT_0e0692d8 != (char *)0x0) && (param_4 != (undefined2 *)0x0)) &&
         (param_5 != (undefined2 *)0x0)) {
        if (*DAT_0e0692d8 == '\0') {
          uVar6 = 100;
        }
        else {
          uVar6 = (uint)*(ushort *)(DAT_0e0692d8 + 0x3c);
        }
        uVar10 = (uint)*(ushort *)(DAT_0e0692d8 + 0x44);
        if (uVar10 == 0) {
          uVar10 = 1;
        }
        lVar2 = (longlong)(int)param_2 * (longlong)(int)uVar6 +
                (longlong)*(int *)(DAT_0e0692d8 + 0x30);
        iVar7 = (int)lVar2;
        uVar11 = FUN_0e068208(iVar7,(int)((ulonglong)lVar2 >> 0x20),uVar10 * 100,0);
        iVar8 = (int)((ulonglong)uVar11 >> 0x20);
        uVar5 = (uint)uVar11;
        if (iVar8 < (int)(uint)(uVar5 < 0x8000)) {
          if ((int)((iVar8 + 1) - (uint)(uVar5 < 0xffff8000)) < 0 ==
              (SBORROW4(iVar8,-1) != SBORROW4(iVar8 + 1,(uint)(uVar5 < 0xffff8000)))) {
            iVar7 = iVar7 - uVar10 * 100 * uVar5;
            uVar4 = (undefined2)uVar11;
          }
          else {
            iVar7 = 0;
            uVar4 = (undefined2)DAT_0e068938;
          }
        }
        else {
          iVar7 = 0;
          uVar4 = 0x7fff;
        }
        *(int *)(pcVar3 + 0x30) = iVar7;
        *param_4 = uVar4;
        uVar10 = (uint)*(ushort *)(pcVar3 + 0x44);
        if (uVar10 == 0) {
          uVar10 = 1;
        }
        lVar2 = (longlong)(int)param_3 * (longlong)(int)uVar6 + (longlong)*(int *)(pcVar3 + 0x34);
        iVar7 = (int)lVar2;
        uVar11 = FUN_0e068208(iVar7,(int)((ulonglong)lVar2 >> 0x20),uVar10 * 100,0);
        iVar8 = (int)((ulonglong)uVar11 >> 0x20);
        uVar6 = (uint)uVar11;
        if (iVar8 < (int)(uint)(uVar6 < 0x8000)) {
          if ((int)((iVar8 + 1) - (uint)(uVar6 < 0xffff8000)) < 0 ==
              (SBORROW4(iVar8,-1) != SBORROW4(iVar8 + 1,(uint)(uVar6 < 0xffff8000)))) {
            iVar7 = iVar7 - uVar10 * 100 * uVar6;
            uVar4 = (undefined2)uVar11;
          }
          else {
            iVar7 = 0;
            uVar4 = (undefined2)DAT_0e068938;
          }
        }
        else {
          iVar7 = 0;
          uVar4 = 0x7fff;
        }
        *(int *)(pcVar3 + 0x34) = iVar7;
        *param_5 = uVar4;
      }
      return;
    }
    *param_4 = (short)param_2;
    *param_5 = (short)param_3;
  }
  return;
}

