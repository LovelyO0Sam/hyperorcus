
void FUN_0e069770(void)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  ushort uVar5;
  bool bVar6;
  byte *pbVar7;
  undefined1 *puVar8;
  byte *pbVar9;
  byte *pbVar10;
  byte *pbVar11;
  byte *pbVar12;
  char *pcVar13;
  char *pcVar14;
  undefined1 *puVar15;
  ushort *puVar16;
  int iVar17;
  undefined4 uVar18;
  ushort *extraout_r1;
  byte *extraout_r1_00;
  undefined4 extraout_r1_01;
  ushort *puVar19;
  undefined4 extraout_r1_02;
  ushort *extraout_r2;
  undefined1 *extraout_r2_00;
  uint uVar20;
  char cVar21;
  undefined8 uVar22;
  
  uVar22 = FUN_0e06951c();
  pbVar9 = DAT_0e0699b0;
  puVar8 = DAT_0e0699ac;
  pbVar7 = DAT_0e0699a8;
  uVar18 = (undefined4)((ulonglong)uVar22 >> 0x20);
  if ((int)uVar22 != 0) {
    return;
  }
  *DAT_0e0699a8 = 0;
  do {
    uVar22 = FUN_0e0694b8(0x20,uVar18,*puVar8);
    puVar19 = (ushort *)((ulonglong)uVar22 >> 0x20);
    bVar6 = (int)uVar22 == 0;
    puVar16 = (ushort *)(uint)bVar6;
    bVar1 = *pbVar9;
    if (puVar16 == extraout_r2) {
      cVar21 = *DAT_0e0699b4;
      *DAT_0e0699b4 = '\0';
      if ((cVar21 == -1) || (puVar19 = (ushort *)(uint)*DAT_0e0699c8, puVar19 == puVar16))
      goto LAB_0e0697ae;
      *DAT_0e0699c8 = bVar6;
      uVar20 = (uint)*DAT_0e0699cc;
      *DAT_0e0699d4 = *DAT_0e0699cc;
      *DAT_0e0699e0 = '\0';
      *DAT_0e0699e4 = '\0';
      puVar19 = DAT_0e0699e8;
      DAT_0e0699e8[2] = 0;
      puVar19[3] = 0;
      if (bVar1 < 2) {
        *pbVar9 = 0;
        *pbVar7 = 0;
      }
      else {
        if (99 < uVar20) {
          uVar20 = 100;
        }
        if (puVar16 == (ushort *)0x0) {
          iVar17 = DAT_0e0699f4;
        }
        else {
          iVar17 = DAT_0e0699ec;
        }
        uVar5 = *(ushort *)(iVar17 + uVar20 * 2);
        cVar21 = '\0';
        puVar16 = DAT_0e0699b8;
        do {
          cVar21 = cVar21 + '\x01';
          puVar19 = puVar16 + 1;
          *puVar16 = uVar5;
          puVar16 = puVar19;
        } while (cVar21 != '\x10');
        *DAT_0e0699d0 = (uint)uVar5 << 4;
        *DAT_0e0699f0 = '\x05';
      }
      bVar6 = true;
    }
    else {
      uVar22 = FUN_0e0694b8(0x20);
      puVar19 = (ushort *)((ulonglong)uVar22 >> 0x20);
      *puVar8 = (int)uVar22 == 0;
      *extraout_r2_00 = 0;
LAB_0e0697ae:
      bVar6 = false;
    }
    if (*pbVar9 == 0) {
      if (*pbVar7 < 0x10) {
        puVar19 = DAT_0e0699b8 + *pbVar7;
LAB_0e0697c6:
        uVar18 = DAT_0e0699c0;
        *(ushort **)(DAT_0e0699bc + 8) = puVar19;
        FUN_0e0802e0(uVar18);
        puVar19 = extraout_r1;
      }
    }
    else if (*pbVar9 == 2) {
      *pbVar7 = 0xf;
      puVar19 = DAT_0e0699f8;
      goto LAB_0e0697c6;
    }
    FUN_0e07d7b8(DAT_0e0699c4,puVar19,0xffffffff,0xffffffff);
    if (*pbVar9 == 0) {
      if (0xf < *pbVar7) {
        *pbVar9 = 1;
      }
      if (bVar6) {
        FUN_0e07022c(3);
      }
    }
    pbVar10 = DAT_0e0699c8;
    if (*pbVar9 == 1) {
      FUN_0e0696a0(DAT_0e0699b8,DAT_0e0699cc,DAT_0e0699d0,*DAT_0e0699c8);
      *DAT_0e0699d4 = *extraout_r1_00;
      FUN_0e07022c(3);
      *pbVar9 = 2;
    }
    else if (*pbVar9 == 3) {
      if (*DAT_0e0699f0 == '\0') {
        FUN_0e069574(DAT_0e0699b8,DAT_0e0699d4,DAT_0e0699d0,*DAT_0e0699c8);
      }
      else {
        *DAT_0e0699f0 = *DAT_0e0699f0 + -1;
      }
      iVar17 = FUN_0e0694b8(0x120);
      pbVar11 = DAT_0e069a04;
      pcVar14 = DAT_0e069a00;
      pbVar12 = DAT_0e0699d4;
      cVar21 = *DAT_0e0699fc;
      if (((iVar17 == 0) || (cVar21 == '\x01')) && (*pbVar10 == 0)) {
        if (*DAT_0e069a00 == '\0') {
          bVar1 = *DAT_0e069a04;
          *DAT_0e069a04 = bVar1 + 1;
          if ((byte)(bVar1 + 1) < 5) goto LAB_0e06990a;
          *pcVar14 = '\x01';
        }
        *pbVar12 = 100;
      }
      else {
        *DAT_0e069a00 = '\0';
        *pbVar11 = 0;
      }
LAB_0e06990a:
      *pbVar9 = 2;
      pcVar14 = DAT_0e069a08;
      pbVar11 = DAT_0e0699cc;
      bVar1 = *pbVar12;
      bVar2 = *DAT_0e0699cc;
      if (bVar2 != bVar1) {
        *DAT_0e0699cc = bVar1;
      }
      pcVar13 = DAT_0e0699e4;
      bVar3 = *pbVar11;
      bVar4 = *pbVar10;
      if (bVar2 != bVar1) {
        bVar6 = true;
      }
      if (bVar3 < 100) {
        *pcVar14 = (bVar3 >> 1) + bVar3 * '\x02' + (bVar3 >> 4);
        puVar15 = DAT_0e069a0c;
        if (cVar21 == '\0' && bVar4 == 0) {
          if (bVar3 != 0) {
            if (0x14 < bVar3) goto LAB_0e06997c;
            cVar21 = '\x01';
            goto LAB_0e069976;
          }
          *pcVar13 = '\x01';
          *puVar15 = 1;
          FUN_0e06d6d4();
        }
      }
      else {
        *pcVar14 = -1;
        if (cVar21 == '\0' && bVar4 == 0) {
LAB_0e06997c:
          cVar21 = '\0';
          *DAT_0e069a0c = 0;
LAB_0e069976:
          *pcVar13 = cVar21;
        }
      }
      if (*DAT_0e0699e0 == *pcVar13) {
        if (!bVar6) goto LAB_0e069816;
      }
      else {
        *DAT_0e0699e0 = *pcVar13;
      }
      FUN_0e07022c(3);
    }
LAB_0e069816:
    if (*DAT_0e0699d8 == 0) {
      if (*pbVar9 == 0) {
        uVar18 = 0x61b;
      }
      else {
        uVar18 = 0x7a12;
      }
      FUN_0e07e2c0(uVar18,0);
      uVar18 = extraout_r1_02;
    }
    else {
      FUN_0e07de80(DAT_0e0699dc);
      uVar18 = extraout_r1_01;
    }
  } while( true );
}

