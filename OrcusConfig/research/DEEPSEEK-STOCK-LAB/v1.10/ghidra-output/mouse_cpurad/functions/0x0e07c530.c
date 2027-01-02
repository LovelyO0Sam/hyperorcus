
void FUN_0e07c530(int param_1,int param_2,int param_3)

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
  
  uVar3 = FUN_0e07c914(param_2);
  uVar4 = FUN_0e07c914(param_3);
  iVar6 = DAT_0e07c770;
  iVar17 = param_1 * 0xc;
  iVar13 = DAT_0e07c770 + param_1 * 0xc;
  iVar5 = FUN_0e0852d6(uVar3);
  if (iVar5 == 0xf) {
    iVar5 = iVar17 + 8;
  }
  else {
    iVar5 = iVar17 + 9;
  }
  pbVar20 = (byte *)(iVar6 + iVar5);
  iVar5 = FUN_0e0852d6(uVar4);
  if (iVar5 == 0xf) {
    iVar5 = iVar17 + 8;
  }
  else {
    iVar5 = iVar17 + 9;
  }
  pbVar14 = (byte *)(iVar6 + iVar5);
  iVar6 = FUN_0e0852d6(uVar3);
  iVar5 = FUN_0e0852d6(uVar4);
  if (iVar6 == iVar5) {
    iVar6 = FUN_0e07c264(uVar3,uVar4,pbVar20);
    if (iVar6 == DAT_0e07c774) goto LAB_0e07c6c8;
    FUN_0e07c3a4(uVar3,uVar4,*pbVar20);
    goto LAB_0e07c5b6;
  }
  piVar7 = (int *)FUN_0e07c974(uVar3);
  piVar8 = (int *)FUN_0e07c974(uVar4);
  uVar9 = FUN_0e07c914(*piVar7);
  uVar10 = FUN_0e07c914(*piVar8);
  iVar6 = FUN_0e07c264(uVar3,uVar9,pbVar20);
  if ((iVar6 == DAT_0e07c774) && (iVar5 = FUN_0e07c264(uVar10,uVar4,pbVar14), iVar5 == iVar6)) {
    uVar11 = FUN_0e07c914(*piVar7);
    uVar12 = FUN_0e07c914(*piVar8);
    iVar6 = FUN_0e0852d6(uVar11);
    if (iVar6 == 0xf) {
      iVar6 = param_1 * 0xc + DAT_0e07c770;
      bVar1 = *(byte *)(iVar6 + 8);
      bVar2 = *(byte *)(iVar6 + 9);
      pbVar19 = (byte *)(iVar17 + 10 + DAT_0e07c770);
      iVar17 = iVar17 + 0xb;
    }
    else {
      iVar6 = FUN_0e0852d6(uVar12);
      if (iVar6 != 0xf) goto LAB_0e07c74a;
      iVar6 = param_1 * 0xc + DAT_0e07c770;
      bVar1 = *(byte *)(iVar6 + 9);
      bVar2 = *(byte *)(iVar6 + 8);
      pbVar19 = (byte *)(iVar17 + 0xb + DAT_0e07c770);
      iVar17 = iVar17 + 10;
    }
    local_38 = (uint)bVar2;
    local_3c = (uint)bVar1;
    uVar15 = *(uint *)piVar8[1];
    pbVar18 = (byte *)(iVar17 + DAT_0e07c770);
    uVar16 = piVar8[3];
    iVar6 = FUN_0e07c0a8((uint *)piVar7[1],pbVar19,piVar7[2] & *(uint *)piVar7[1]);
    if (iVar6 == DAT_0e07c774) {
      iVar5 = FUN_0e07c0a8(piVar8[1],pbVar18,uVar15 & uVar16);
      if (iVar5 == iVar6) {
        *(uint *)(*piVar7 + 0x200) = 1 << (uint)*pbVar19 | *(uint *)(*piVar7 + 0x200);
        *(uint *)(*piVar8 + 0x200) = 1 << *pbVar18 | *(uint *)(*piVar8 + 0x200);
        *(uint *)(*piVar7 + (byte)(*pbVar19 << 2) + 0x80) = local_3c | 0x80000000;
        *(uint *)(*piVar8 + (uint)*pbVar18 * 4 + 0x180) = local_38 | 0x80000000;
LAB_0e07c6c8:
        iVar6 = DAT_0e07c770;
        *(undefined4 *)(DAT_0e07c770 + param_1 * 0xc + 4) = uVar4;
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
      FUN_0e07c0ec(piVar7[1]);
    }
  }
LAB_0e07c74a:
  FUN_0e07c3a4(uVar3,uVar9,*pbVar20);
  FUN_0e07c3a4(uVar10,uVar4,*pbVar14);
  FUN_0e07c0fc(piVar7,piVar8,iVar13);
LAB_0e07c5b6:
  FUN_0e085246(iVar13);
  return;
}

