
void FUN_0e0c532a(uint param_1,int param_2,byte *param_3,char param_4,undefined4 param_5,
                 undefined4 param_6)

{
  byte bVar1;
  char cVar2;
  ushort *puVar3;
  int iVar4;
  undefined4 *puVar5;
  byte *pbVar6;
  undefined1 *puVar7;
  short *psVar8;
  byte *pbVar9;
  int iVar10;
  char *pcVar11;
  undefined4 extraout_r1;
  undefined4 uVar12;
  uint uVar13;
  int unaff_r4;
  int unaff_r5;
  uint unaff_r6;
  bool bVar14;
  
  puVar7 = DAT_0e0c56ac;
  iVar4 = DAT_0e0c569c;
  puVar3 = DAT_0e0c53c8;
  iVar10 = DAT_0e0c53b8;
  if (unaff_r6 == *param_3) {
    param_6._3_1_ = param_4;
  }
  if (param_1 < *DAT_0e0c53c8) {
    if (param_1 < 0x34) {
      if (param_6._3_1_ != '\0') {
        *(uint *)(DAT_0e0c53b8 + 0x54c) = *DAT_0e0c53c8 - 0x13;
        *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x14;
      }
      goto LAB_0e0c534a;
    }
    if ((int)param_1 < (int)(*DAT_0e0c53c8 - 0x50)) {
      if (param_6._3_1_ == '\0') goto LAB_0e0c534a;
      *(uint *)(DAT_0e0c569c + 0x54c) = *DAT_0e0c53c8 - 0x13;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
      if (unaff_r5 == 0) goto LAB_0e0c53fc;
      *(uint *)(iVar4 + 0x54c) = (uint)*puVar3 - param_2;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
LAB_0e0c558c:
      if (param_6._3_1_ == '\0') goto switchD_0e0c4f16_caseD_2;
      goto LAB_0e0c5596;
    }
    if ((int)param_1 < (int)(*DAT_0e0c53c8 - 0x50)) goto LAB_0e0c534a;
    if (param_6._3_1_ == '\0') {
      DAT_0e0c56a0[2] = 1;
      goto switchD_0e0c4f16_caseD_2;
    }
    if (unaff_r5 != 0) {
      *(uint *)(DAT_0e0c569c + 0x54c) = ((uint)*DAT_0e0c53c8 - param_2) + (uint)*DAT_0e0c53c8;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
      goto LAB_0e0c558c;
    }
    if (*DAT_0e0c56f8 != '\0') {
      *(uint *)(DAT_0e0c569c + 0x54c) = *DAT_0e0c53c8 - 0x13;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
    }
LAB_0e0c53fc:
    if (param_6._3_1_ == '\0') goto switchD_0e0c4f16_caseD_2;
LAB_0e0c5406:
    puVar5 = DAT_0e0c56a0;
    DAT_0e0c56a0[0x100] = DAT_0e0c56a0[0x100] | 1;
    puVar5[0x3b4] = DAT_0e0c56a4;
    *puVar5 = 1;
  }
  else {
    if ((int)(*DAT_0e0c56fc - 0x50) <= (int)param_1) {
      if (param_6._3_1_ == '\0') {
        DAT_0e0c56a0[2] = 1;
        *puVar7 = 0;
        goto switchD_0e0c4f16_caseD_2;
      }
      if (unaff_r5 != 0) {
        *(uint *)(DAT_0e0c569c + 0x54c) = ((uint)*DAT_0e0c53c8 - param_2) + (uint)*DAT_0e0c53c8;
        *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
        *puVar7 = 0;
        goto LAB_0e0c558c;
      }
      *DAT_0e0c56ac = 0;
      goto LAB_0e0c53fc;
    }
    uVar13 = *(uint *)(DAT_0e0c569c + 0x54c);
    *(undefined4 *)(DAT_0e0c569c + 0x54) = 1;
    if ((*puVar3 < uVar13) && (*(int *)(iVar4 + 0x554) + 10U < uVar13 - *puVar3)) {
      *(uint *)(iVar4 + 0x54c) = uVar13 - *puVar3;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
    }
    *puVar7 = 0;
LAB_0e0c534a:
    if (param_6._3_1_ == '\0') goto switchD_0e0c4f16_caseD_2;
    if (unaff_r5 == 0) goto LAB_0e0c5406;
LAB_0e0c5596:
    puVar5 = DAT_0e0c56a0;
    DAT_0e0c56a0[2] = 1;
    puVar5[-0x26bf] = 4;
  }
  thunk_FUN_0e0c27fa(DAT_0e0c56a4 + -0x40,DAT_0e0c56a4,*(byte *)(unaff_r4 + 0x149) + 1);
  pbVar6 = DAT_0e0c56a8;
  bVar1 = *(byte *)(unaff_r4 + 0x10a);
  *DAT_0e0c56ac = 0;
  psVar8 = DAT_0e0c56b0;
  bVar14 = ((bVar1 ^ *pbVar6) & 1) != 0;
  if (bVar14) {
    DAT_0e0c56b0[1] = DAT_0e0c56b0[1] + 1;
  }
  else {
    *pbVar6 = *pbVar6 ^ 1;
    *psVar8 = *psVar8 + 1;
  }
  pbVar9 = DAT_0e0c56b4;
  if (-1 < (int)((*DAT_0e0c56b4 + 1 ^ (uint)(bVar1 >> 1)) << 0x1f)) {
    *DAT_0e0c56b4 = *DAT_0e0c56b4 ^ 1;
    FUN_0e0c5bbc(1);
  }
  FUN_0e0c4b8c(DAT_0e0c56a4);
  if (unaff_r5 == 0) {
    *(byte *)(unaff_r4 + 0x14a) = *pbVar6 | *pbVar9 << 1;
    *(undefined1 *)(unaff_r4 + 0x189) = 4;
  }
  uVar13 = (uint)(*(byte *)(unaff_r4 + 0x10a) >> 2);
  *DAT_0e0c56b8 = uVar13;
  if (-1 < (int)(uVar13 << 0x1f)) {
    *DAT_0e0c56bc = 1;
  }
  cVar2 = *(char *)(unaff_r4 + 0x10b);
  *DAT_0e0c56c0 = 0;
  if (!bVar14) {
    if ((((cVar2 != -0x58) && (psVar8[2] = psVar8[2] + 1, cVar2 != -0x57)) &&
        (iVar10 = FUN_0e0c5c2c(), iVar10 == 0)) && (2 < *(byte *)(unaff_r4 + 0x109))) {
      pcVar11 = DAT_0e0c56c4 + 1;
      *DAT_0e0c56c4 = *(byte *)(unaff_r4 + 0x109) - 1;
      thunk_FUN_0e0c27fa(pcVar11,DAT_0e0c56c8);
      FUN_0e0c4590();
    }
    if (*DAT_0e0c56cc == '\0') {
      *DAT_0e0c56d0 = 0;
    }
  }
  if ((*(char *)(unaff_r4 + 0x10b) == -0x57) && (*DAT_0e0c56cc != '\x01')) {
    *DAT_0e0c56cc = '\x01';
  }
  uVar12 = DAT_0e0c56d4;
  if (*(char *)(unaff_r4 + 4) == '\0') {
    *(undefined1 *)(unaff_r4 + 4) = 1;
    FUN_0e0c462c(uVar12);
    iVar10 = FUN_0e0c2328();
    if (iVar10 != 0) {
      FUN_0e0c233e(DAT_0e0c56d4);
    }
    FUN_0e0c233e(DAT_0e0c56d8,1);
    FUN_0e0c233e(DAT_0e0c56dc,0);
    iVar10 = DAT_0e0c56e4;
    if (*(char *)(unaff_r4 + 8) != '\0') {
      uVar12 = *DAT_0e0c56e0;
      *(char *)(unaff_r4 + 8) = (char)extraout_r1;
      *(undefined4 *)(iVar10 + 0x10) = uVar12;
      uVar12 = DAT_0e0c56ec;
      *(undefined2 *)(iVar10 + 8) = *DAT_0e0c56e8;
      *(undefined1 *)(iVar10 + 0xf) = *DAT_0e0c56f0;
      FUN_0e0c4b6c(uVar12,1);
      FUN_0e0c233e();
      FUN_0e0c233e(DAT_0e0c56f4,extraout_r1);
    }
  }
switchD_0e0c4f16_caseD_2:
  if (*(int *)(DAT_0e0c5160 + 0x214) == 1) {
    *(undefined4 *)(DAT_0e0c5160 + 0x214) = 0;
  }
  return;
}

