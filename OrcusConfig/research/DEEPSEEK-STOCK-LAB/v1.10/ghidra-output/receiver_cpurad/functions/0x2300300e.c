
void FUN_2300300e(uint param_1,int param_2,byte *param_3,char param_4,undefined4 param_5,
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
  
  puVar7 = DAT_23003390;
  iVar4 = DAT_23003380;
  puVar3 = DAT_230030ac;
  iVar10 = DAT_2300309c;
  if (unaff_r6 == *param_3) {
    param_6._3_1_ = param_4;
  }
  if (param_1 < *DAT_230030ac) {
    if (param_1 < 0x34) {
      if (param_6._3_1_ != '\0') {
        *(uint *)(DAT_2300309c + 0x54c) = *DAT_230030ac - 0x13;
        *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x14;
      }
      goto LAB_2300302e;
    }
    if ((int)param_1 < (int)(*DAT_230030ac - 0x50)) {
      if (param_6._3_1_ == '\0') goto LAB_2300302e;
      *(uint *)(DAT_23003380 + 0x54c) = *DAT_230030ac - 0x13;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
      if (unaff_r5 == 0) goto LAB_230030e0;
      *(uint *)(iVar4 + 0x54c) = (uint)*puVar3 - param_2;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
LAB_23003270:
      if (param_6._3_1_ == '\0') goto switchD_23002bfa_caseD_2;
      goto LAB_2300327a;
    }
    if ((int)param_1 < (int)(*DAT_230030ac - 0x50)) goto LAB_2300302e;
    if (param_6._3_1_ == '\0') {
      DAT_23003384[2] = 1;
      goto switchD_23002bfa_caseD_2;
    }
    if (unaff_r5 != 0) {
      *(uint *)(DAT_23003380 + 0x54c) = ((uint)*DAT_230030ac - param_2) + (uint)*DAT_230030ac;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
      goto LAB_23003270;
    }
    if (*DAT_230033dc != '\0') {
      *(uint *)(DAT_23003380 + 0x54c) = *DAT_230030ac - 0x13;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
    }
LAB_230030e0:
    if (param_6._3_1_ == '\0') goto switchD_23002bfa_caseD_2;
LAB_230030ea:
    puVar5 = DAT_23003384;
    DAT_23003384[0x100] = DAT_23003384[0x100] | 1;
    puVar5[0x3b4] = DAT_23003388;
    *puVar5 = 1;
  }
  else {
    if ((int)(*DAT_230033e0 - 0x50) <= (int)param_1) {
      if (param_6._3_1_ == '\0') {
        DAT_23003384[2] = 1;
        *puVar7 = 0;
        goto switchD_23002bfa_caseD_2;
      }
      if (unaff_r5 != 0) {
        *(uint *)(DAT_23003380 + 0x54c) = ((uint)*DAT_230030ac - param_2) + (uint)*DAT_230030ac;
        *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
        *puVar7 = 0;
        goto LAB_23003270;
      }
      *DAT_23003390 = 0;
      goto LAB_230030e0;
    }
    uVar13 = *(uint *)(DAT_23003380 + 0x54c);
    *(undefined4 *)(DAT_23003380 + 0x54) = 1;
    if ((*puVar3 < uVar13) && (*(int *)(iVar4 + 0x554) + 10U < uVar13 - *puVar3)) {
      *(uint *)(iVar4 + 0x54c) = uVar13 - *puVar3;
      *(int *)(iVar4 + 0x548) = *(int *)(iVar4 + 0x54c) + -0x14;
    }
    *puVar7 = 0;
LAB_2300302e:
    if (param_6._3_1_ == '\0') goto switchD_23002bfa_caseD_2;
    if (unaff_r5 == 0) goto LAB_230030ea;
LAB_2300327a:
    puVar5 = DAT_23003384;
    DAT_23003384[2] = 1;
    puVar5[-0x26bf] = 4;
  }
  thunk_FUN_0e0c27fa(DAT_23003388 + -0x40,DAT_23003388,*(byte *)(unaff_r4 + 0x149) + 1);
  pbVar6 = DAT_2300338c;
  bVar1 = *(byte *)(unaff_r4 + 0x10a);
  *DAT_23003390 = 0;
  psVar8 = DAT_23003394;
  bVar14 = ((bVar1 ^ *pbVar6) & 1) != 0;
  if (bVar14) {
    DAT_23003394[1] = DAT_23003394[1] + 1;
  }
  else {
    *pbVar6 = *pbVar6 ^ 1;
    *psVar8 = *psVar8 + 1;
  }
  pbVar9 = DAT_23003398;
  if (-1 < (int)((*DAT_23003398 + 1 ^ (uint)(bVar1 >> 1)) << 0x1f)) {
    *DAT_23003398 = *DAT_23003398 ^ 1;
    FUN_230038a0(1);
  }
  FUN_23002870(DAT_23003388);
  if (unaff_r5 == 0) {
    *(byte *)(unaff_r4 + 0x14a) = *pbVar6 | *pbVar9 << 1;
    *(undefined1 *)(unaff_r4 + 0x189) = 4;
  }
  uVar13 = (uint)(*(byte *)(unaff_r4 + 0x10a) >> 2);
  *DAT_2300339c = uVar13;
  if (-1 < (int)(uVar13 << 0x1f)) {
    *DAT_230033a0 = 1;
  }
  cVar2 = *(char *)(unaff_r4 + 0x10b);
  *DAT_230033a4 = 0;
  if (!bVar14) {
    if ((((cVar2 != -0x58) && (psVar8[2] = psVar8[2] + 1, cVar2 != -0x57)) &&
        (iVar10 = FUN_23003910(), iVar10 == 0)) && (2 < *(byte *)(unaff_r4 + 0x109))) {
      pcVar11 = DAT_230033a8 + 1;
      *DAT_230033a8 = *(byte *)(unaff_r4 + 0x109) - 1;
      thunk_FUN_0e0c27fa(pcVar11,DAT_230033ac);
      FUN_23002274();
    }
    if (*DAT_230033b0 == '\0') {
      *DAT_230033b4 = 0;
    }
  }
  if ((*(char *)(unaff_r4 + 0x10b) == -0x57) && (*DAT_230033b0 != '\x01')) {
    *DAT_230033b0 = '\x01';
  }
  uVar12 = DAT_230033b8;
  if (*(char *)(unaff_r4 + 4) == '\0') {
    *(undefined1 *)(unaff_r4 + 4) = 1;
    FUN_23002310(uVar12);
    iVar10 = func_0x2300000c();
    if (iVar10 != 0) {
      func_0x23000022(DAT_230033b8);
    }
    func_0x23000022(DAT_230033bc,1);
    func_0x23000022(DAT_230033c0,0);
    iVar10 = DAT_230033c8;
    if (*(char *)(unaff_r4 + 8) != '\0') {
      uVar12 = *DAT_230033c4;
      *(char *)(unaff_r4 + 8) = (char)extraout_r1;
      *(undefined4 *)(iVar10 + 0x10) = uVar12;
      uVar12 = DAT_230033d0;
      *(undefined2 *)(iVar10 + 8) = *DAT_230033cc;
      *(undefined1 *)(iVar10 + 0xf) = *DAT_230033d4;
      FUN_23002850(uVar12,1);
      func_0x23000022();
      func_0x23000022(DAT_230033d8,extraout_r1);
    }
  }
switchD_23002bfa_caseD_2:
  if (*(int *)(DAT_23002e44 + 0x214) == 1) {
    *(undefined4 *)(DAT_23002e44 + 0x214) = 0;
  }
  return;
}

