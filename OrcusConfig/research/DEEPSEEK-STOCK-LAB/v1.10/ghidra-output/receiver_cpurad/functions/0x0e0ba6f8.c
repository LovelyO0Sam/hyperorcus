
void FUN_0e0ba6f8(int param_1,int param_2,int param_3)

{
  byte bVar1;
  byte bVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  int *piVar8;
  undefined4 uVar9;
  undefined4 uVar10;
  undefined4 uVar11;
  undefined4 uVar12;
  int iVar13;
  byte *pbVar14;
  uint uVar15;
  uint uVar16;
  int iVar17;
  byte *pbVar18;
  byte *pbVar19;
  byte *pbVar20;
  uint local_3c;
  uint local_38;
  
  uVar3 = FUN_0e0baaa8(param_2);
  uVar4 = FUN_0e0baaa8(param_3);
  iVar6 = DAT_0e0ba938;
  iVar17 = param_1 * 0xc;
  iVar13 = DAT_0e0ba938 + param_1 * 0xc;
  iVar5 = FUN_0e0c1d9c(uVar3);
  if (iVar5 == 0xf) {
    iVar5 = iVar17 + 8;
  }
  else {
    iVar5 = iVar17 + 9;
  }
  pbVar20 = (byte *)(iVar6 + iVar5);
  iVar5 = FUN_0e0c1d9c(uVar4);
  if (iVar5 == 0xf) {
    iVar5 = iVar17 + 8;
  }
  else {
    iVar5 = iVar17 + 9;
  }
  pbVar14 = (byte *)(iVar6 + iVar5);
  iVar6 = FUN_0e0c1d9c(uVar3);
  iVar5 = FUN_0e0c1d9c(uVar4);
  if (iVar6 == iVar5) {
    iVar6 = FUN_0e0ba42c(uVar3,uVar4,pbVar20);
    if (iVar6 == DAT_0e0ba93c) goto LAB_0e0ba890;
    FUN_0e0ba56c(uVar3,uVar4,*pbVar20);
    goto LAB_0e0ba77e;
  }
  piVar7 = (int *)FUN_0e0bab20(uVar3);
  piVar8 = (int *)FUN_0e0bab20(uVar4);
  uVar9 = FUN_0e0baaa8(*piVar7);
  uVar10 = FUN_0e0baaa8(*piVar8);
  iVar6 = FUN_0e0ba42c(uVar3,uVar9,pbVar20);
  if ((iVar6 == DAT_0e0ba93c) && (iVar5 = FUN_0e0ba42c(uVar10,uVar4,pbVar14), iVar5 == iVar6)) {
    uVar11 = FUN_0e0baaa8(*piVar7);
    uVar12 = FUN_0e0baaa8(*piVar8);
    iVar6 = FUN_0e0c1d9c(uVar11);
    if (iVar6 == 0xf) {
      iVar6 = param_1 * 0xc + DAT_0e0ba938;
      bVar1 = *(byte *)(iVar6 + 8);
      bVar2 = *(byte *)(iVar6 + 9);
      pbVar19 = (byte *)(iVar17 + 10 + DAT_0e0ba938);
      iVar17 = iVar17 + 0xb;
    }
    else {
      iVar6 = FUN_0e0c1d9c(uVar12);
      if (iVar6 != 0xf) goto LAB_0e0ba912;
      iVar6 = param_1 * 0xc + DAT_0e0ba938;
      bVar1 = *(byte *)(iVar6 + 9);
      bVar2 = *(byte *)(iVar6 + 8);
      pbVar19 = (byte *)(iVar17 + 0xb + DAT_0e0ba938);
      iVar17 = iVar17 + 10;
    }
    local_38 = (uint)bVar2;
    local_3c = (uint)bVar1;
    uVar15 = *(uint *)piVar8[1];
    pbVar18 = (byte *)(iVar17 + DAT_0e0ba938);
    uVar16 = piVar8[3];
    iVar6 = FUN_0e0ba270((uint *)piVar7[1],pbVar19,piVar7[2] & *(uint *)piVar7[1]);
    if (iVar6 == DAT_0e0ba93c) {
      iVar5 = FUN_0e0ba270(piVar8[1],pbVar18,uVar15 & uVar16);
      if (iVar5 == iVar6) {
        *(uint *)(*piVar7 + 0x200) = 1 << (uint)*pbVar19 | *(uint *)(*piVar7 + 0x200);
        *(uint *)(*piVar8 + 0x200) = 1 << *pbVar18 | *(uint *)(*piVar8 + 0x200);
        *(uint *)(*piVar7 + (byte)(*pbVar19 << 2) + 0x80) = local_3c | 0x80000000;
        *(uint *)(*piVar8 + (uint)*pbVar18 * 4 + 0x180) = local_38 | 0x80000000;
LAB_0e0ba890:
        iVar6 = DAT_0e0ba938;
        *(undefined4 *)(DAT_0e0ba938 + param_1 * 0xc + 4) = uVar4;
        *(undefined4 *)(iVar6 + param_1 * 0xc) = uVar3;
        if (param_2 + 0xacfd4000U < 0x1065) {
          iVar6 = 0x100;
        }
        else {
          iVar6 = 0x80;
        }
        *(uint *)(iVar6 + param_2) = *pbVar20 | 0x80000000;
        if (param_3 + 0xacfd4000U < 0x1065) {
          iVar6 = 0x100;
        }
        else {
          iVar6 = 0x80;
        }
        *(uint *)(iVar6 + param_3) = *pbVar14 | 0x80000000;
        return;
      }
      FUN_0e0ba2b4(piVar7[1]);
    }
  }
LAB_0e0ba912:
  FUN_0e0ba56c(uVar3,uVar9,*pbVar20);
  FUN_0e0ba56c(uVar10,uVar4,*pbVar14);
  FUN_0e0ba2c4(piVar7,piVar8,iVar13);
LAB_0e0ba77e:
  FUN_0e0c1d0c(iVar13);
  return;
}

