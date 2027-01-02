
void FUN_0e07477c(undefined4 *param_1,int param_2,undefined4 param_3)

{
  bool bVar1;
  int iVar2;
  ushort uVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  uint uVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  code *pcVar9;
  uint uVar10;
  undefined6 uVar11;
  
  uVar3 = *(ushort *)(param_1 + 6);
  if ((int)((uint)uVar3 << 0x1c) < 0) {
    if (param_2 == 1) {
      uVar3 = uVar3 | 0x10;
    }
    else {
      uVar3 = uVar3 | 0x20;
    }
    *(ushort *)(param_1 + 6) = uVar3;
LAB_0e0747bc:
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(param_3);
    }
    InstructionSynchronizationBarrier(0xf);
    return;
  }
  uVar6 = uVar3 & 7;
  if (param_2 != 2) goto switchD_0e0747a4_caseD_1;
LAB_0e074794:
  iVar2 = FUN_0e080a58(param_1);
  if (iVar2 != 0) {
    uVar3 = *(ushort *)(param_1 + 6);
    switch(iVar2) {
    case 1:
      goto switchD_0e0747a4_caseD_1;
    default:
      uVar10 = uVar3 & 7;
      if (uVar10 == uVar6) goto LAB_0e07491c;
      puVar8 = (undefined4 *)0x0;
      pcVar9 = (code *)0x0;
      iVar2 = 0;
      goto LAB_0e0747d8;
    case 3:
      uVar3 = uVar3 & 0xfff8 | 6;
      pcVar9 = *(code **)param_1[4];
      *(ushort *)(param_1 + 6) = uVar3;
      if (uVar6 == 6) goto LAB_0e074896;
      puVar8 = (undefined4 *)0x0;
      uVar10 = 6;
      iVar2 = 0;
      goto LAB_0e0747d8;
    case 4:
      uVar3 = uVar3 & 0xfff8 | 4;
      pcVar9 = *(code **)(param_1[4] + 4);
      *(ushort *)(param_1 + 6) = uVar3;
      if (uVar6 == 4) goto LAB_0e074896;
      puVar8 = (undefined4 *)0x0;
      uVar10 = 4;
      iVar2 = 0;
      goto LAB_0e0747d8;
    case 5:
      uVar3 = uVar3 & 0xfff8 | 5;
      pcVar9 = *(code **)(param_1[4] + 8);
      *(ushort *)(param_1 + 6) = uVar3;
      if (uVar6 == 5) goto LAB_0e074896;
      puVar8 = (undefined4 *)0x0;
      uVar10 = 5;
      iVar2 = 0;
      goto LAB_0e0747d8;
    }
  }
  goto LAB_0e0747bc;
switchD_0e0747a4_caseD_1:
  iVar2 = param_1[5];
  uVar3 = *(ushort *)(param_1 + 6);
  if (iVar2 < 0) {
    puVar8 = (undefined4 *)*param_1;
    *param_1 = 0;
    param_1[1] = 0;
    uVar3 = uVar3 & 0xfff8 | 1;
LAB_0e074946:
    *(ushort *)(param_1 + 6) = uVar3;
LAB_0e074948:
    uVar3 = *(ushort *)(param_1 + 6);
    pcVar9 = (code *)0x0;
    uVar10 = uVar3 & 7;
    if (uVar10 == uVar6) {
LAB_0e074958:
      if (puVar8 != (undefined4 *)0x0) {
        *(ushort *)(param_1 + 6) = uVar3 | 8;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority(param_3);
        }
        InstructionSynchronizationBarrier(0xf);
        goto LAB_0e07496a;
      }
LAB_0e074896:
      if (pcVar9 == (code *)0x0) goto LAB_0e07491c;
      *(ushort *)(param_1 + 6) = uVar3 | 8;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(param_3);
      }
      InstructionSynchronizationBarrier(0xf);
LAB_0e0748aa:
      (*pcVar9)(param_1,DAT_0e074994);
    }
    else {
LAB_0e0747d8:
      if (param_1[2] == 0) goto LAB_0e074958;
      *(ushort *)(param_1 + 6) = uVar3 | 8;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(param_3);
      }
      InstructionSynchronizationBarrier(0xf);
      puVar4 = (undefined4 *)param_1[2];
      if (puVar4 != (undefined4 *)0x0) {
        puVar7 = (undefined4 *)*puVar4;
        while (puVar4 != (undefined4 *)0x0) {
          (*(code *)puVar4[1])(param_1,puVar4,uVar10,iVar2);
          if (puVar7 == (undefined4 *)0x0) {
            puVar5 = puVar7;
          }
          else {
            puVar5 = (undefined4 *)*puVar7;
          }
          puVar4 = puVar7;
          puVar7 = puVar5;
        }
      }
LAB_0e07496a:
      while (puVar8 != (undefined4 *)0x0) {
        puVar4 = (undefined4 *)*puVar8;
        FUN_0e080ab0(param_1,puVar8,uVar10,iVar2);
        puVar8 = puVar4;
      }
      if (pcVar9 != (code *)0x0) goto LAB_0e0748aa;
    }
    param_3 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      param_3 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *(ushort *)(param_1 + 6) = *(ushort *)(param_1 + 6) & 0xfff7;
  }
  else {
    uVar10 = uVar3 & 7;
    if (uVar10 - 5 < 2) {
      uVar3 = uVar3 & 0xfff8;
      puVar8 = (undefined4 *)*param_1;
      *param_1 = 0;
      param_1[1] = 0;
      if (uVar10 == 6) {
        for (puVar4 = puVar8; puVar4 != (undefined4 *)0x0; puVar4 = (undefined4 *)*puVar4) {
          *(short *)((int)param_1 + 0x1a) = *(short *)((int)param_1 + 0x1a) + 1;
        }
        uVar3 = uVar3 | 2;
      }
      *(ushort *)(param_1 + 6) = uVar3;
      uVar11 = FUN_0e080a58(param_1);
      if ((int)uVar11 != 0) {
        uVar3 = (ushort)((uint6)uVar11 >> 0x20) | 0x20;
        goto LAB_0e074946;
      }
      goto LAB_0e074948;
    }
    if (uVar10 == 4) {
      *(ushort *)(param_1 + 6) = uVar3 & 0xfff8;
      uVar11 = FUN_0e080a58(param_1);
      if ((int)uVar11 != 0) {
        *(ushort *)(param_1 + 6) = (ushort)((uint6)uVar11 >> 0x20) | 0x20;
      }
    }
    uVar3 = *(ushort *)(param_1 + 6);
    uVar10 = uVar3 & 7;
    if (uVar10 != uVar6) {
      puVar8 = (undefined4 *)0x0;
      pcVar9 = (code *)0x0;
      goto LAB_0e0747d8;
    }
  }
LAB_0e07491c:
  uVar3 = *(ushort *)(param_1 + 6);
  uVar6 = (uint)uVar3;
  if (-1 < (int)(uVar6 << 0x1b)) goto LAB_0e074980;
  *(ushort *)(param_1 + 6) = uVar3 & 0xffef;
  uVar6 = uVar6 & 7;
  goto switchD_0e0747a4_caseD_1;
LAB_0e074980:
  if (-1 < (int)(uVar6 << 0x1a)) goto LAB_0e0747bc;
  *(ushort *)(param_1 + 6) = uVar3 & 0xffdf;
  uVar6 = uVar6 & 7;
  goto LAB_0e074794;
}

