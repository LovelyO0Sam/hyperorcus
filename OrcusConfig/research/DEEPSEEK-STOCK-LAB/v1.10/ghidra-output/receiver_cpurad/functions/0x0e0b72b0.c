
undefined4 FUN_0e0b72b0(int param_1,int param_2,int param_3,undefined4 param_4)

{
  byte bVar1;
  bool bVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  undefined4 uVar10;
  int iVar11;
  byte *pbVar12;
  byte bVar13;
  uint *puVar14;
  uint uVar15;
  uint uVar16;
  byte *pbVar17;
  
  bVar1 = *(byte *)(param_2 + 0x19);
  uVar4 = *(uint *)(*(int *)(param_1 + 4) + 0x10);
  bVar13 = bVar1 & 1;
  iVar3 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  uVar7 = (*(ushort *)(param_2 + 0x1a) & 0x1fff) >> 0xb;
  uVar5 = (uint)*(ushort *)(param_3 + 0x10);
  uVar8 = *(byte *)(param_2 + 0x18) & 0x7f;
  uVar9 = *(ushort *)(param_2 + 0x1a) & 0x7ff;
  if ((bVar1 & 1) != 0) {
    if (((bVar1 & 3) == 1) && (uVar6 = uVar7 * uVar9 + uVar9, uVar6 <= uVar5)) {
      uVar5 = uVar6;
    }
    bVar13 = 1;
  }
  uVar6 = (*(uint *)(uVar4 + uVar8 * 0x20 + 0x918) & 0xffff) * 4;
  uVar16 = uVar9 + 3 & 0xfffffffc;
  uVar15 = uVar6 / uVar16;
  uVar6 = uVar9 * uVar15 + (uVar6 - uVar16 * uVar15);
  if ((uVar6 < uVar5) && (uVar15 < uVar7 + 1)) {
    uVar10 = 0xfffffff5;
  }
  else {
    if (uVar6 <= uVar5) {
      uVar5 = uVar6;
    }
    if (uVar5 == 0) {
      uVar6 = 1;
    }
    else {
      if ((*(byte *)(param_2 + 0x18) & 0x7f) == 0) {
        uVar15 = 3;
        uVar6 = 0x7f;
      }
      else {
        uVar6 = *(uint *)(iVar3 + 0x2ac);
        uVar15 = *(uint *)(iVar3 + 0x2b0);
      }
      if (uVar6 < uVar5) {
        uVar5 = uVar7 * uVar9 + uVar9;
        uVar5 = (uVar6 / uVar5) * uVar5;
      }
      uVar6 = ((uVar9 - 1) + uVar5) / uVar9;
      if (uVar15 < uVar6) {
        uVar6 = (uVar7 + 1) * (uVar15 / (uVar7 + 1));
        uVar5 = uVar9 * uVar6;
      }
    }
    *(uint *)(iVar3 + uVar8 * 4 + 0x2b4) = uVar5;
    uVar10 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar10 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    if (bVar13 == 0) {
      uVar7 = 0;
    }
    else {
      uVar7 = (uVar7 + 1) * 0x20000000 & 0x60000000;
    }
    *(uint *)(uVar8 * 0x20 + uVar4 + 0x910) = DAT_0e0b748c & uVar6 << 0x13 | uVar5 & 0x7ffff | uVar7
    ;
    iVar11 = uVar4 + uVar8 * 0x20;
    uVar7 = *(uint *)(iVar11 + 0x900);
    if ((uVar7 & 0x8000) == 0) {
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar10);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar10 = 0xfffffffe;
    }
    else {
      if ((bVar1 & 3) == 1) {
        if ((*(ushort *)(iVar3 + 0x368) & 1) == 0) {
          uVar7 = uVar7 | 0x20000000;
        }
        else {
          uVar7 = uVar7 | 0x10000000;
        }
      }
      if (*(char *)(param_2 + 0x18) == -0x80) {
        uVar7 = uVar7 | 0x80000000;
      }
      else {
        uVar7 = uVar7 | 0x84000000;
      }
      *(uint *)(iVar11 + 0x900) = uVar7;
      pbVar12 = *(byte **)(param_3 + 0xc);
      puVar14 = (uint *)(uVar4 + (uVar8 + 1) * 0x1000);
      for (; uVar6 != 0; uVar6 = uVar6 - 1) {
        uVar4 = *(ushort *)(param_2 + 0x1a) & 0x7ff;
        if (uVar5 <= uVar4) {
          uVar4 = uVar5;
        }
        pbVar17 = pbVar12;
        for (uVar7 = 0; uVar7 < uVar4; uVar7 = uVar7 + 4) {
          uVar9 = (uint)*pbVar17;
          if (uVar7 + 1 < uVar4) {
            uVar9 = (uint)CONCAT11(pbVar17[1],*pbVar17);
          }
          if (uVar7 + 2 < uVar4) {
            uVar9 = uVar9 | (uint)pbVar17[2] << 0x10;
          }
          if (uVar7 + 3 < uVar4) {
            uVar9 = uVar9 | (uint)pbVar17[3] << 0x18;
          }
          *puVar14 = uVar9;
          pbVar17 = pbVar17 + 4;
        }
        pbVar12 = pbVar12 + uVar4;
        uVar5 = uVar5 - uVar4;
      }
      thunk_FUN_0e0c27ac(iVar3 + 0x9c,1 << uVar8,uVar4,uVar5,param_4);
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar10);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar10 = 0;
    }
  }
  return uVar10;
}

