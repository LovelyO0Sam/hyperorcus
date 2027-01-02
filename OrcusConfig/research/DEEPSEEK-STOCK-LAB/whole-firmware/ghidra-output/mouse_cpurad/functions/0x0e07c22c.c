
int FUN_0e07c22c(int param_1,int param_2,byte *param_3)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  uint *puVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  byte bVar10;
  byte bVar11;
  
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  puVar6 = *(uint **)(param_1 + 4);
  if (param_1 == param_2) {
    uVar8 = *puVar6 & ~(*(uint *)(param_1 + 8) | *(uint *)(param_1 + 0xc));
    uVar9 = *puVar6;
    if (uVar8 != 0) {
      uVar9 = uVar8;
    }
    iVar2 = FUN_0e07c070(puVar6,param_3,uVar9,*(uint *)(param_1 + 0xc),param_1,uVar5,param_3);
    goto LAB_0e07c266;
  }
  uVar9 = *(uint *)(param_1 + 8) & *(uint *)(param_2 + 0xc) & **(uint **)(param_2 + 4) & *puVar6;
  iVar3 = FUN_0e0851ec();
  if (iVar3 == 0) {
    iVar2 = FUN_0e07c8d4();
    if (param_1 == iVar2) {
      uVar8 = *(uint *)(param_1 + 0xc);
LAB_0e07c31a:
      uVar7 = uVar9 & ~uVar8;
      if ((uVar9 & ~uVar8) != 0) goto LAB_0e07c2aa;
    }
    else {
      iVar2 = FUN_0e07c8d4();
      if (param_2 == iVar2) {
        uVar8 = *(uint *)(param_2 + 8);
        goto LAB_0e07c31a;
      }
    }
    uVar7 = uVar9;
  }
  else {
    iVar2 = FUN_0e07c8d4();
    uVar7 = *(uint *)(iVar2 + 8);
    iVar2 = FUN_0e07c8d4();
    uVar8 = *(uint *)(iVar2 + 0xc);
    iVar2 = FUN_0e07c8d4();
    uVar7 = uVar7 & uVar8 & uVar9 & **(uint **)(iVar2 + 4);
  }
LAB_0e07c2aa:
  iVar4 = FUN_0e07c070(*(undefined4 *)(param_1 + 4),param_3,uVar7);
  if (iVar4 == DAT_0e07c368) {
    bVar11 = *param_3;
    iVar2 = FUN_0e07c070(*(undefined4 *)(param_2 + 4));
    if (iVar2 == iVar4) {
      bVar10 = *param_3;
      if (iVar3 != 0) {
        *param_3 = 0xff;
        iVar3 = FUN_0e07c8d4();
        iVar4 = FUN_0e07c070(*(undefined4 *)(iVar3 + 4),param_3,uVar7);
        if (iVar4 != iVar2) goto LAB_0e07c2ee;
      }
      iVar3 = FUN_0e08526a(param_1);
      if (iVar3 == 3) {
        uVar9 = (uint)*param_3;
        *(uint *)(*(int *)(param_1 + 0x10) + (uVar9 & 0x3f) * 4 + 0x80) = uVar9 | 0x80000000;
        *(uint *)(*(int *)(param_2 + 0x10) + uVar9 * 4 + 0x180) = uVar9 | 0x80000000;
      }
      goto LAB_0e07c266;
    }
    bVar10 = 0xff;
    iVar4 = iVar2;
  }
  else {
    bVar10 = 0xff;
    bVar11 = 0xff;
  }
LAB_0e07c2ee:
  iVar2 = iVar4;
  FUN_0e07c0b4(*(undefined4 *)(param_1 + 4),bVar11);
  FUN_0e07c0b4(*(undefined4 *)(param_2 + 4),bVar10);
  iVar3 = FUN_0e07c8d4();
  FUN_0e07c0b4(*(undefined4 *)(iVar3 + 4),*param_3);
LAB_0e07c266:
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return iVar2;
}

