
void FUN_0e0c4ea8(undefined4 param_1,uint3 param_2,undefined4 param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  byte bVar3;
  ushort *puVar4;
  ushort *puVar5;
  int iVar6;
  undefined1 *puVar7;
  undefined4 *puVar8;
  int iVar9;
  byte *pbVar10;
  short *psVar11;
  byte *pbVar12;
  int iVar13;
  int iVar14;
  int iVar15;
  char *pcVar16;
  int extraout_r1;
  uint uVar17;
  undefined4 extraout_r1_00;
  ushort uVar18;
  int iVar19;
  uint uVar20;
  undefined4 uVar21;
  ushort uVar22;
  undefined4 *puVar23;
  uint uVar24;
  int iVar25;
  bool bVar26;
  bool bVar27;
  char cVar28;
  
  iVar19 = DAT_0e0c5164;
  puVar23 = DAT_0e0c5160;
  uVar24 = (uint)param_2;
  if (DAT_0e0c5160[0x83] == 1) {
    DAT_0e0c5160[0x83] = 0;
    iVar15 = DAT_0e0c5168;
    cVar28 = *(char *)(iVar19 + 0x189);
    if (cVar28 == '\x01') {
      cVar28 = *(char *)(iVar19 + 8);
      *(undefined4 *)(DAT_0e0c5168 + 0x54) = 1;
      if (cVar28 == '\0') {
        if (*(uint *)(iVar15 + 0x554) < 0xd3) {
          iVar19 = 0xe7;
          goto LAB_0e0c4ee0;
        }
      }
      else if (*(uint *)(iVar15 + 0x554) < 0x1cd) {
        iVar19 = 0x1e1;
LAB_0e0c4ee0:
        *(int *)(iVar15 + 0x54c) = iVar19;
        *(int *)(iVar15 + 0x548) = *(int *)(iVar15 + 0x54c) + -0x14;
      }
LAB_0e0c4eee:
      *(undefined4 *)(DAT_0e0c516c + 0x508) = 4;
    }
    else if (cVar28 == '\x06') {
      uVar20 = *(uint *)(DAT_0e0c5168 + 0x540);
      *DAT_0e0c5170 = (short)uVar20;
      puVar5 = DAT_0e0c5178;
      puVar4 = DAT_0e0c5174;
      if ((uVar20 & 0xffff) < (uint)*DAT_0e0c5174) {
        *(undefined4 *)(iVar15 + 0x54) = 1;
        if ((uVar20 & 0xffff) - 0x11 < 5) {
          if (*(uint *)(iVar15 + 0x554) < *puVar4 - 0x27) {
            uVar18 = *puVar4;
LAB_0e0c4f60:
            iVar19 = uVar18 - 0x13;
            goto LAB_0e0c4ee0;
          }
        }
        else if (*(uint *)(iVar15 + 0x554) < *DAT_0e0c5178 - 0x27) {
          uVar18 = *DAT_0e0c5178;
          goto LAB_0e0c4f60;
        }
      }
      else {
        uVar20 = uVar20 & 0xffff;
        if ((int)(uVar20 + 9) < (int)(*DAT_0e0c5178 - 0x14)) {
          *(undefined4 *)(iVar15 + 0x54) = 1;
          if (*(uint *)(iVar15 + 0x554) < (*puVar5 - uVar20) - 0x1e) {
            *(uint *)(iVar15 + 0x54c) = *puVar5 - uVar20;
            *(int *)(iVar15 + 0x548) = *(int *)(iVar15 + 0x54c) + -0x14;
            *DAT_0e0c517c = 1;
          }
          else {
            puVar23[0x86] = 0;
            puVar23[3] = 1;
          }
        }
        else {
          *(uint *)(iVar15 + 0x54c) = (*DAT_0e0c5178 - uVar20) + (uint)*DAT_0e0c5174;
          *(int *)(iVar15 + 0x548) = *(int *)(iVar15 + 0x54c) + -0x14;
          puVar23[0x86] = 0;
          puVar23[3] = 1;
          thunk_FUN_0e0c1e18(2);
          puVar23[2] = 1;
        }
      }
      goto LAB_0e0c4eee;
    }
  }
  iVar19 = DAT_0e0c5164;
  puVar23 = DAT_0e0c5160;
  if (DAT_0e0c5160[0x86] != 1) goto switchD_0e0c4f16_caseD_2;
  DAT_0e0c5160[0x86] = 0;
  uVar20 = DAT_0e0c53bc;
  iVar13 = DAT_0e0c53b8;
  iVar6 = DAT_0e0c53b4;
  iVar14 = DAT_0e0c5394;
  iVar15 = DAT_0e0c5184;
  switch(*(undefined1 *)(iVar19 + 0x189)) {
  case 1:
    if ((puVar23[899] != 1) || (puVar23[900] != (uint)*DAT_0e0c5180)) {
      *(undefined4 *)(DAT_0e0c5394 + 0xc) = 1;
      *(undefined4 *)(iVar14 + -0x9afc) = 4;
      break;
    }
    iVar25 = DAT_0e0c5184 + 0x40;
    iVar13 = thunk_FUN_0e0c27fa(DAT_0e0c5184,iVar25,*(byte *)(iVar19 + 0x89) + 1,DAT_0e0c5184,
                                param_1,uVar24,param_3);
    iVar6 = DAT_0e0c5190;
    iVar14 = DAT_0e0c5168;
    if (*(char *)(iVar19 + 8) == '\0') {
      if ((*(uint *)(iVar19 + 0x48) & DAT_0e0c5188) == DAT_0e0c537c) {
        puVar23[0x1c4] = 0x1c;
        *(undefined1 *)(iVar19 + 10) = 0xad;
        puVar8 = DAT_0e0c5380;
        *(undefined4 *)(iVar13 + -0x3e) = *DAT_0e0c5380;
        *(undefined1 *)(iVar13 + -0x3a) = *(undefined1 *)(puVar8 + 1);
        *(undefined1 *)(iVar19 + 9) = 10;
        *(undefined4 *)(iVar13 + 0x40) = *(undefined4 *)(iVar19 + 9);
        *(undefined4 *)(iVar15 + 0x44) = *(undefined4 *)(iVar13 + -0x3c);
        uVar1 = *(undefined1 *)(iVar13 + -0x36);
        *(undefined2 *)(iVar15 + 0x48) = *(undefined2 *)(iVar13 + -0x38);
        *(undefined1 *)(iVar15 + 0x4a) = uVar1;
        *puVar23 = 1;
        puVar23[0x100] = puVar23[0x100] | 1;
        puVar23[0x3b4] = iVar25;
        *(undefined1 *)(iVar19 + 0x189) = 3;
        uVar1 = *(undefined1 *)puVar8;
        *(undefined1 *)(DAT_0e0c5384 + 2) = 0;
        uVar2 = *(undefined1 *)(iVar19 + 0x4b);
        *DAT_0e0c5388 = uVar1;
        *DAT_0e0c538c = 1;
        *DAT_0e0c5390 = uVar2;
        FUN_0e0c4cc8();
      }
      break;
    }
    if ((*(uint *)(iVar19 + 0x48) & DAT_0e0c5188) != DAT_0e0c518c) break;
    uVar22 = *(ushort *)(iVar19 + 0x50) << 8 | *(ushort *)(iVar19 + 0x50) >> 8;
    uVar18 = *(ushort *)(iVar19 + 0x52) << 8 | *(ushort *)(iVar19 + 0x52) >> 8;
    if (*(short *)(DAT_0e0c5190 + 2) == 0x101) {
      if ((*(ushort *)(DAT_0e0c5190 + 10) == uVar22) && (*(ushort *)(DAT_0e0c5190 + 0xc) == uVar18))
      {
LAB_0e0c5096:
        uVar1 = *(undefined1 *)(iVar19 + 0x4b);
        *DAT_0e0c5194 = 0;
        *DAT_0e0c5198 = 0;
        *DAT_0e0c519c = uVar1;
        FUN_0e0c4cc8();
        puVar7 = DAT_0e0c51a0;
        uVar1 = *(undefined1 *)(iVar19 + 0x52);
        *DAT_0e0c51a0 = *(undefined1 *)(iVar19 + 0x4c);
        puVar7[1] = *(undefined1 *)(iVar19 + 0x4d);
        puVar7[2] = *(undefined1 *)(iVar19 + 0x4e);
        puVar7[3] = *(undefined1 *)(iVar19 + 0x4f);
        *DAT_0e0c51a4 = uVar18;
        *DAT_0e0c51a8 = uVar1;
        uVar24 = FUN_0e0c234c();
        iVar9 = DAT_0e0c5378;
        iVar13 = DAT_0e0c5374;
        puVar7 = DAT_0e0c51b0;
        iVar14 = DAT_0e0c51ac;
        cVar28 = *(char *)(iVar6 + 0xe);
        if (cVar28 == '\0') {
          *DAT_0e0c51b0 = *(undefined1 *)(DAT_0e0c51ac + uVar24 % 0x27);
          puVar7[1] = *(undefined1 *)(iVar14 + (uVar24 + 0x14) % 0x27);
        }
        else if (cVar28 == '\x01') {
          *(undefined1 *)(DAT_0e0c5378 + 2) = *(undefined1 *)(DAT_0e0c5374 + (uVar24 + 10) % 0x27);
          *(undefined1 *)(iVar9 + 3) = *(undefined1 *)(iVar13 + (uVar24 + 0x1e) % 0x27);
        }
        FUN_0e0c4434();
        puVar8 = DAT_0e0c51b4;
        *(undefined1 *)(iVar19 + 10) = 0xad;
        uVar21 = *puVar8;
        *(undefined1 *)(iVar19 + 0xb) = *(undefined1 *)(iVar6 + 0xe);
        iVar14 = DAT_0e0c51b8;
        uVar1 = *(undefined1 *)(puVar8 + 1);
        *(undefined4 *)(iVar19 + 0xc) = uVar21;
        *(undefined1 *)(iVar14 + 4) = uVar1;
        *(undefined1 *)(iVar19 + 9) = 0xb;
        *(undefined4 *)(iVar19 + 0x89) = *(undefined4 *)(iVar19 + 9);
        *(undefined4 *)(iVar15 + 0x44) = *(undefined4 *)(iVar14 + 1);
        *(undefined4 *)(iVar15 + 0x48) = *(undefined4 *)(iVar14 + 5);
        *(undefined1 *)(iVar19 + 0x189) = 3;
        puVar23 = DAT_0e0c5160;
        DAT_0e0c5160[0x1c4] = 0x1c;
        puVar23[0x100] = puVar23[0x100] | 1;
        puVar23[0x3b4] = iVar25;
        *puVar23 = 1;
        uVar1 = *(undefined1 *)puVar8;
        *(undefined1 *)(DAT_0e0c51bc + 2) = 0;
        *DAT_0e0c51c0 = uVar1;
        break;
      }
      *(undefined4 *)(DAT_0e0c5168 + 0xc) = 1;
    }
    else {
      if ((*(char *)(DAT_0e0c5190 + 2) == '\0') || (*(ushort *)(DAT_0e0c5190 + 10) == uVar22))
      goto LAB_0e0c5096;
      *(undefined4 *)(DAT_0e0c5168 + 0xc) = 1;
    }
    *(undefined4 *)(iVar14 + 0x54c) = 2000;
    *(int *)(iVar14 + 0x548) = *(int *)(iVar14 + 0x54c) + -0x14;
    break;
  case 3:
    puVar23[1] = 1;
    puVar23[0x100] = puVar23[0x100] & 0xfffffffe;
    if (*(char *)(iVar19 + 8) != '\0') {
      puVar23[0x38c] = *DAT_0e0c5398;
    }
    iVar15 = DAT_0e0c5394;
    bVar3 = *(byte *)(DAT_0e0c53a0 + (uint)*(byte *)(DAT_0e0c539c + 0xe));
    *DAT_0e0c53a4 = bVar3;
    *(uint *)(iVar15 + 0xe3c) = (uint)bVar3;
    *(int *)(iVar15 + 0xe40) = 1 << (uint)bVar3;
    FUN_0e0c4574(*DAT_0e0c5388);
    puVar23 = DAT_0e0c53ac;
    *(undefined4 *)(extraout_r1 + 0xed0) = DAT_0e0c53a8;
    *(undefined1 *)(iVar19 + 0x189) = 8;
    *puVar23 = 0;
    puVar7 = DAT_0e0c53b0;
    *(undefined1 *)(iVar19 + 5) = 1;
    *puVar7 = 0;
    break;
  case 4:
    *(undefined4 *)(DAT_0e0c53b4 + 0x508) = 1;
    *(uint *)(iVar6 + 0xa400) = *(uint *)(iVar6 + 0xa400) & 0xfffffffe;
    *(undefined4 *)(iVar6 + 0xa004) = 1;
    *(undefined1 *)(iVar19 + 0x189) = 8;
    break;
  case 6:
    *(undefined4 *)(DAT_0e0c53b8 + 0x54) = 1;
    iVar15 = DAT_0e0c5394;
    iVar14 = *(int *)(iVar13 + 0x554);
    uVar17 = (uint)*DAT_0e0c53c0;
    bVar27 = (*(uint *)(iVar19 + 0x148) & 0xff00ff00) == uVar20;
    if (bVar27) {
      *DAT_0e0c53c4 = 1;
    }
    puVar7 = DAT_0e0c56ac;
    iVar13 = DAT_0e0c569c;
    puVar4 = DAT_0e0c53c8;
    iVar6 = DAT_0e0c53b8;
    uVar20 = iVar14 + uVar17 & 0xffff;
    if ((*(int *)(iVar15 + 0xe0c) == 1) && (*(uint *)(iVar15 + 0xe10) == (uint)*DAT_0e0c53a4)) {
      uVar24 = CONCAT13(1,(int3)uVar24);
    }
    cVar28 = (char)(uVar24 >> 0x18);
    if (uVar20 < *DAT_0e0c53c8) {
      if (uVar20 < 0x34) {
        if (cVar28 != '\0') {
          *(uint *)(DAT_0e0c53b8 + 0x54c) = *DAT_0e0c53c8 - 0x13;
          *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x14;
        }
        goto LAB_0e0c534a;
      }
      if ((int)uVar20 < (int)(*DAT_0e0c53c8 - 0x50)) {
        if (cVar28 == '\0') goto LAB_0e0c534a;
        *(uint *)(DAT_0e0c569c + 0x54c) = *DAT_0e0c53c8 - 0x13;
        *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
        if (!bVar27) goto LAB_0e0c53fc;
        *(uint *)(iVar13 + 0x54c) = *puVar4 - uVar17;
        *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
LAB_0e0c558c:
        if (cVar28 == '\0') break;
        goto LAB_0e0c5596;
      }
      if ((int)uVar20 < (int)(*DAT_0e0c53c8 - 0x50)) goto LAB_0e0c534a;
      if (cVar28 == '\0') {
        DAT_0e0c56a0[2] = 1;
        break;
      }
      if (bVar27) {
        *(uint *)(DAT_0e0c569c + 0x54c) = (*DAT_0e0c53c8 - uVar17) + (uint)*DAT_0e0c53c8;
        *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
        goto LAB_0e0c558c;
      }
      if (*DAT_0e0c56f8 != '\0') {
        *(uint *)(DAT_0e0c569c + 0x54c) = *DAT_0e0c53c8 - 0x13;
        *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
      }
LAB_0e0c53fc:
      if (cVar28 == '\0') break;
LAB_0e0c5406:
      puVar23 = DAT_0e0c56a0;
      DAT_0e0c56a0[0x100] = DAT_0e0c56a0[0x100] | 1;
      puVar23[0x3b4] = DAT_0e0c56a4;
      *puVar23 = 1;
    }
    else {
      if ((int)(*DAT_0e0c56fc - 0x50) <= (int)uVar20) {
        if (cVar28 == '\0') {
          DAT_0e0c56a0[2] = 1;
          *puVar7 = 0;
          break;
        }
        if (bVar27) {
          *(uint *)(DAT_0e0c569c + 0x54c) = (*DAT_0e0c53c8 - uVar17) + (uint)*DAT_0e0c53c8;
          *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
          *puVar7 = 0;
          goto LAB_0e0c558c;
        }
        *DAT_0e0c56ac = 0;
        goto LAB_0e0c53fc;
      }
      uVar20 = *(uint *)(DAT_0e0c569c + 0x54c);
      *(undefined4 *)(DAT_0e0c569c + 0x54) = 1;
      if ((*puVar4 < uVar20) && (*(int *)(iVar13 + 0x554) + 10U < uVar20 - *puVar4)) {
        *(uint *)(iVar13 + 0x54c) = uVar20 - *puVar4;
        *(int *)(iVar13 + 0x548) = *(int *)(iVar13 + 0x54c) + -0x14;
      }
      *puVar7 = 0;
LAB_0e0c534a:
      if (cVar28 == '\0') break;
      if (!bVar27) goto LAB_0e0c5406;
LAB_0e0c5596:
      puVar8 = DAT_0e0c56a0;
      DAT_0e0c56a0[2] = 1;
      puVar23 = puVar8 + -0x2800;
      puVar8[-0x26bf] = 4;
    }
    thunk_FUN_0e0c27fa(DAT_0e0c56a4 + -0x40,DAT_0e0c56a4,*(byte *)(iVar19 + 0x149) + 1,puVar23,
                       param_1,uVar24,param_3);
    pbVar10 = DAT_0e0c56a8;
    bVar3 = *(byte *)(iVar19 + 0x10a);
    *DAT_0e0c56ac = 0;
    psVar11 = DAT_0e0c56b0;
    bVar26 = ((bVar3 ^ *pbVar10) & 1) != 0;
    if (bVar26) {
      DAT_0e0c56b0[1] = DAT_0e0c56b0[1] + 1;
    }
    else {
      *pbVar10 = *pbVar10 ^ 1;
      *psVar11 = *psVar11 + 1;
    }
    pbVar12 = DAT_0e0c56b4;
    if (-1 < (int)((*DAT_0e0c56b4 + 1 ^ (uint)(bVar3 >> 1)) << 0x1f)) {
      *DAT_0e0c56b4 = *DAT_0e0c56b4 ^ 1;
      FUN_0e0c5bbc(1);
    }
    FUN_0e0c4b8c(DAT_0e0c56a4);
    if (!bVar27) {
      *(byte *)(iVar19 + 0x14a) = *pbVar10 | *pbVar12 << 1;
      *(undefined1 *)(iVar19 + 0x189) = 4;
    }
    uVar24 = (uint)(*(byte *)(iVar19 + 0x10a) >> 2);
    *DAT_0e0c56b8 = uVar24;
    if (-1 < (int)(uVar24 << 0x1f)) {
      *DAT_0e0c56bc = 1;
    }
    cVar28 = *(char *)(iVar19 + 0x10b);
    *DAT_0e0c56c0 = 0;
    if (!bVar26) {
      if ((((cVar28 != -0x58) && (psVar11[2] = psVar11[2] + 1, cVar28 != -0x57)) &&
          (iVar15 = FUN_0e0c5c2c(), iVar15 == 0)) && (2 < *(byte *)(iVar19 + 0x109))) {
        pcVar16 = DAT_0e0c56c4 + 1;
        *DAT_0e0c56c4 = *(byte *)(iVar19 + 0x109) - 1;
        thunk_FUN_0e0c27fa(pcVar16,DAT_0e0c56c8);
        FUN_0e0c4590();
      }
      if (*DAT_0e0c56cc == '\0') {
        *DAT_0e0c56d0 = 0;
      }
    }
    if ((*(char *)(iVar19 + 0x10b) == -0x57) && (*DAT_0e0c56cc != '\x01')) {
      *DAT_0e0c56cc = '\x01';
    }
    uVar21 = DAT_0e0c56d4;
    if (*(char *)(iVar19 + 4) == '\0') {
      *(undefined1 *)(iVar19 + 4) = 1;
      FUN_0e0c462c(uVar21);
      iVar15 = FUN_0e0c2328();
      if (iVar15 != 0) {
        FUN_0e0c233e(DAT_0e0c56d4);
      }
      FUN_0e0c233e(DAT_0e0c56d8,1);
      FUN_0e0c233e(DAT_0e0c56dc,0);
      iVar15 = DAT_0e0c56e4;
      if (*(char *)(iVar19 + 8) != '\0') {
        uVar21 = *DAT_0e0c56e0;
        *(char *)(iVar19 + 8) = (char)extraout_r1_00;
        *(undefined4 *)(iVar15 + 0x10) = uVar21;
        uVar21 = DAT_0e0c56ec;
        *(undefined2 *)(iVar15 + 8) = *DAT_0e0c56e8;
        *(undefined1 *)(iVar15 + 0xf) = *DAT_0e0c56f0;
        FUN_0e0c4b6c(uVar21,1);
        FUN_0e0c233e();
        FUN_0e0c233e(DAT_0e0c56f4,extraout_r1_00);
      }
    }
  }
switchD_0e0c4f16_caseD_2:
  if (DAT_0e0c5160[0x85] == 1) {
    DAT_0e0c5160[0x85] = 0;
  }
  return;
}

