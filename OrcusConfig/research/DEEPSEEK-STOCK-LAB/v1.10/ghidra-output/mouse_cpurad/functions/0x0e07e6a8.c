
undefined8 FUN_0e07e6a8(int *param_1,int param_2,uint param_3,int param_4)

{
  bool bVar1;
  uint *puVar2;
  undefined4 *puVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  uint unaff_r6;
  uint uVar10;
  undefined4 uVar11;
  undefined4 *puVar12;
  int iVar13;
  
  if (param_4 == -1 && param_3 == 0xffffffff) {
    param_3 = 0;
    param_4 = 0;
  }
  else {
    param_1[2] = param_2;
    puVar2 = DAT_0e07e7c0;
    uVar11 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar11 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar7 = getBasePriority(), uVar7 == 0 || 0x60 < uVar7)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar8 = (param_4 + 1) - (uint)(param_3 != 0xffffffff);
    if (iVar8 < 0 == (SBORROW4(param_4,-1) != SBORROW4(param_4 + 1,(uint)(param_3 != 0xffffffff))))
    {
      unaff_r6 = FUN_0e07e65c(param_1,param_2,param_3 + 1,iVar8,param_4);
      uVar7 = *puVar2;
      uVar10 = puVar2[1];
      uVar9 = param_3 + 1 + unaff_r6;
      param_4 = param_4 + (uint)(0xfffffffe < param_3) +
                ((int)unaff_r6 >> 0x1f) + (uint)CARRY4(param_3 + 1,unaff_r6);
      bVar1 = true;
      param_1[4] = uVar9;
      param_1[5] = param_4;
      param_3 = uVar9 + uVar7;
      param_4 = param_4 + uVar10 + CARRY4(uVar9,uVar7);
    }
    else {
      uVar7 = -*DAT_0e07e7c0 - 2;
      iVar8 = uVar7 - param_3;
      iVar4 = (((-1 - DAT_0e07e7c0[1]) - (uint)(*DAT_0e07e7c0 == 0xffffffff)) - param_4) -
              (uint)(uVar7 < param_3);
      if (iVar4 < (int)(uint)(iVar8 == 0)) {
        iVar8 = 1;
        iVar4 = 0;
      }
      bVar1 = false;
      param_1[4] = iVar8;
      param_1[5] = iVar4;
    }
    puVar3 = (undefined4 *)FUN_0e07e64c();
    iVar8 = DAT_0e07e7c4;
    puVar12 = *(undefined4 **)(DAT_0e07e7c4 + 4);
    for (; puVar3 != (undefined4 *)0x0; puVar3 = (undefined4 *)*puVar3) {
      uVar7 = puVar3[4];
      iVar13 = puVar3[5];
      uVar9 = param_1[4];
      iVar4 = param_1[5];
      if ((int)((iVar4 - iVar13) - (uint)(uVar9 < uVar7)) < 0 !=
          (SBORROW4(iVar4,iVar13) != SBORROW4(iVar4 - iVar13,(uint)(uVar9 < uVar7)))) {
        puVar12 = (undefined4 *)puVar3[1];
        puVar3[4] = uVar7 - uVar9;
        puVar3[5] = (iVar13 - iVar4) - (uint)(uVar7 < uVar9);
        *param_1 = (int)puVar3;
        param_1[1] = (int)puVar12;
        *puVar12 = param_1;
        puVar3[1] = param_1;
        goto LAB_0e07e770;
      }
      param_1[4] = uVar9 - uVar7;
      param_1[5] = (iVar4 - iVar13) - (uint)(uVar9 < uVar7);
      if (puVar12 == puVar3) break;
    }
    *param_1 = iVar8;
    param_1[1] = (int)puVar12;
    *puVar12 = param_1;
    *(int **)(iVar8 + 4) = param_1;
LAB_0e07e770:
    piVar5 = (int *)FUN_0e07e64c();
    if ((param_1 == piVar5) && (*DAT_0e07e7c8 == 0)) {
      if (!bVar1) {
        unaff_r6 = FUN_0e07e65c();
      }
      uVar6 = FUN_0e085c66(unaff_r6);
      FUN_0e07a428(uVar6,0);
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar11);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  return CONCAT44(param_4,param_3);
}

