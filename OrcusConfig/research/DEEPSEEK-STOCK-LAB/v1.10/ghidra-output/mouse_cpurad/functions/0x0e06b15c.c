
/* WARNING: Removing unreachable block (ram,0x0e06b234) */
/* WARNING: Removing unreachable block (ram,0x0e06b214) */
/* WARNING: Type propagation algorithm not settling */

void FUN_0e06b15c(void)

{
  undefined2 uVar1;
  undefined2 uVar2;
  char cVar3;
  ushort uVar4;
  undefined4 uVar5;
  int iVar6;
  byte *pbVar7;
  byte *pbVar8;
  char *pcVar9;
  undefined1 auVar10 [2];
  int iVar11;
  undefined4 uVar12;
  undefined4 uVar13;
  uint uVar14;
  undefined2 *puVar15;
  code *pcVar16;
  uint uVar17;
  int iVar18;
  byte bVar19;
  undefined1 uVar20;
  char cVar22;
  byte bVar21;
  undefined4 *puVar23;
  int iVar24;
  uint uVar25;
  bool bVar26;
  char local_84;
  undefined1 local_83;
  ushort local_82;
  undefined1 local_80 [2];
  char local_7e;
  ushort local_7d;
  undefined1 local_78;
  undefined1 local_77;
  char local_76;
  char local_75;
  ushort local_74;
  undefined2 local_72;
  undefined2 local_70;
  undefined2 local_6e;
  undefined2 local_6c;
  int local_66;
  uint local_62;
  undefined1 local_5c [2];
  undefined4 local_5a;
  int local_1e;
  
  iVar6 = DAT_0e06b478;
  uVar5 = DAT_0e06b474;
switchD_0e06b18a_caseD_3:
  FUN_0e07d4cc(uVar5,&local_84,0xffffffff,0xffffffff);
  iVar11 = FUN_0e06fff0();
  if (iVar11 == 1) goto LAB_0e06b1e0;
  goto LAB_0e06b17e;
LAB_0e06b1e0:
  iVar11 = thunk_FUN_23003f48();
  if (iVar11 == 7) goto switchD_0e06b18a_caseD_3;
LAB_0e06b17e:
  cVar22 = local_84;
  iVar18 = DAT_0e06bd50;
  puVar23 = DAT_0e06bab0;
  iVar11 = DAT_0e06baa8;
  pbVar8 = DAT_0e06b724;
  pbVar7 = DAT_0e06b484;
  bVar21 = local_80[0];
  auVar10 = local_80;
  switch(local_83) {
  case 1:
    if (local_84 == '\x01') {
      if (bVar21 == 0x10) {
        *DAT_0e06b47c = *DAT_0e06b47c + '\x01';
        *DAT_0e06b480 = *DAT_0e06b480 | 2;
      }
      else if (bVar21 == 0x11) {
        *DAT_0e06b47c = *DAT_0e06b47c + -1;
        *DAT_0e06b480 = *DAT_0e06b480 | 2;
      }
    }
    goto switchD_0e06b18a_caseD_3;
  case 2:
    iVar24 = (uint)local_82 * 0xc;
    iVar11 = DAT_0e06bd50 + iVar24;
    if (local_84 == '\x01') {
      *(undefined1 *)(DAT_0e06bd50 + iVar24) = 1;
      *(char *)(iVar11 + 2) = local_7e;
      uVar4 = local_7d << 8 | local_7d >> 8;
      *(ushort *)(iVar11 + 5) = uVar4;
      *(byte *)(iVar11 + 1) = bVar21;
      *(ushort *)(iVar11 + 3) = uVar4 - 2;
      if ((bVar21 == 1) || (bVar21 == 4)) {
        *(byte *)(iVar11 + 7) = local_80[1];
      }
      iVar11 = 0;
      cVar22 = '\0';
      do {
        if (*(char *)(iVar18 + iVar11 * 0xc) != '\0') {
          cVar22 = cVar22 + '\x01';
        }
        iVar11 = iVar11 + 1;
      } while (iVar11 != 8);
      if (cVar22 == '\x01') {
        FUN_0e07e998(DAT_0e06bd54,iVar18,0x20,0,0,0);
      }
    }
    else if (*(char *)(iVar11 + 2) == -1) {
      *(undefined4 *)(DAT_0e06bd50 + iVar24) = 0;
      *(undefined4 *)(iVar11 + 4) = 0;
      *(undefined4 *)(iVar11 + 8) = 0;
    }
    break;
  default:
    goto switchD_0e06b18a_caseD_3;
  case 4:
    uVar14 = 0;
    bVar26 = false;
    uVar17 = (uint)*DAT_0e06b724;
    if (local_84 != '\x01') {
      do {
        if (((int)(uint)bVar21 >> (uVar14 & 0xff) & 1U) != 0) {
          uVar17 = uVar17 & ~(1 << (uVar14 & 0xff));
          bVar26 = true;
        }
        uVar14 = uVar14 + 1;
      } while (uVar14 != 8);
      if (bVar26) {
        *DAT_0e06b724 = (byte)uVar17;
      }
      iVar11 = 2;
LAB_0e06b538:
      if (pbVar8[iVar11] != local_80[1]) goto LAB_0e06b542;
      bVar21 = 0;
LAB_0e06b4d8:
      pbVar8[iVar11] = bVar21;
      *DAT_0e06b728 = *DAT_0e06b728 | 8;
      goto LAB_0e06b4ec;
    }
    do {
      if (((int)(uint)bVar21 >> (uVar14 & 0xff) & 1U) != 0) {
        bVar26 = true;
        uVar17 = uVar17 | 1 << (uVar14 & 0xff) & 0xffU;
      }
      uVar14 = uVar14 + 1;
    } while (uVar14 != 8);
    if (bVar26) {
      *DAT_0e06b724 = (byte)uVar17;
    }
    iVar11 = 2;
    do {
      if (pbVar8[iVar11] == 0) {
        bVar21 = local_80[1];
        goto LAB_0e06b4d8;
      }
      iVar11 = iVar11 + 1;
    } while (iVar11 != 8);
LAB_0e06b4ec:
    iVar11 = FUN_0e06fff0();
    if (iVar11 == 0) {
      FUN_0e070720((int)local_5c + 1,3);
      uVar12 = 8;
      uVar13 = 6;
      local_5c[0] = 3;
      puVar15 = (undefined2 *)((int)local_5c + 1);
      goto LAB_0e06b50a;
    }
    iVar11 = FUN_0e06fff0();
    if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
    iVar11 = thunk_FUN_23003f48();
    if (iVar11 == 7) goto LAB_0e06b412;
    FUN_0e070720(&local_5a,3);
    uVar12 = 3;
    local_5c[0] = 8;
    goto LAB_0e06b572;
  case 5:
    if (local_84 == '\x01') {
      iVar11 = FUN_0e06fff0();
      if (iVar11 == 0) {
        local_5c[1] = local_80[1];
        local_5c[0] = 1;
        local_5a = CONCAT31(local_5a._1_3_,local_80[0]);
LAB_0e06bbe4:
        uVar12 = 3;
        goto LAB_0e06bbe6;
      }
      iVar11 = FUN_0e06fff0();
      if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
      iVar11 = thunk_FUN_23003f48();
      if (iVar11 == 7) goto LAB_0e06b412;
      local_5a._0_2_ = CONCAT11(local_80[1],1);
      uVar20 = local_80[0];
    }
    else {
      iVar11 = FUN_0e06fff0();
      if (iVar11 == 0) {
        local_5a = local_5a & 0xffffff00;
        local_5c = (undefined1  [2])0x1;
        goto LAB_0e06bbe4;
      }
      iVar11 = FUN_0e06fff0();
      if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
      iVar11 = thunk_FUN_23003f48();
      if (iVar11 == 7) goto LAB_0e06b412;
      uVar20 = 0;
      local_5a = CONCAT22(local_5a._2_2_,1);
    }
    local_5a._0_3_ = CONCAT12(uVar20,(undefined2)local_5a);
    uVar20 = 3;
    goto LAB_0e06bc18;
  case 6:
    if (local_84 == '\x01') {
      iVar11 = FUN_0e06fff0();
      if (iVar11 == 0) {
        uVar12 = 2;
        local_5c[1] = local_80[0];
        local_5c[0] = 2;
        goto LAB_0e06bbe6;
      }
      iVar11 = FUN_0e06fff0();
      if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
      iVar11 = thunk_FUN_23003f48();
      if (iVar11 == 7) goto LAB_0e06b412;
      uVar20 = 2;
      local_5a._0_2_ = CONCAT11(local_80[0],2);
    }
    else {
      iVar11 = FUN_0e06fff0();
      if (iVar11 == 0) {
        uVar12 = 2;
        local_5c = (undefined1  [2])0x2;
LAB_0e06bbe6:
        uVar13 = 9;
        puVar15 = (undefined2 *)local_5c;
LAB_0e06b50a:
        FUN_0e06dfac(uVar13,puVar15,uVar12);
        goto switchD_0e06b18a_caseD_3;
      }
      iVar11 = FUN_0e06fff0();
      if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
      iVar11 = thunk_FUN_23003f48();
      if (iVar11 == 7) goto LAB_0e06b412;
      uVar20 = 2;
      local_5a = CONCAT22(local_5a._2_2_,2);
    }
LAB_0e06bc18:
    uVar12 = 6;
    local_5c[0] = uVar20;
LAB_0e06b572:
    thunk_FUN_23003fd0(uVar12,local_5c);
    goto LAB_0e06b412;
  case 7:
    switch(bVar21) {
    case 1:
      if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
      uVar17 = *DAT_0e06b484 - 1;
      if (DAT_0e06b484[1] != uVar17) {
        uVar14 = DAT_0e06b484[1] + 1;
        if ((int)uVar17 <= (int)uVar14) {
          uVar14 = uVar17;
        }
LAB_0e06b282:
        DAT_0e06b484[1] = (byte)uVar14;
        puVar15 = DAT_0e06b488;
        uVar1 = *(undefined2 *)(pbVar7 + (uVar14 & 0xff) * 4 + 2);
        *DAT_0e06b488 = uVar1;
        uVar2 = *(undefined2 *)(pbVar7 + (uVar14 & 0xff) * 4 + 4);
        puVar15[1] = uVar2;
        iVar11 = DAT_0e06b478;
        iVar18 = (uint)*(byte *)(DAT_0e06b478 + 4) * 0xe9 + DAT_0e06b478;
        *(byte *)(iVar18 + 0x40) = (byte)uVar14;
        *(undefined2 *)(iVar18 + 0x37) = uVar1;
        *(undefined2 *)(iVar18 + 0x39) = uVar2;
        *(undefined1 *)(iVar18 + 0x5e) = 0;
        FUN_0e068c18();
        iVar11 = (uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11;
        if (*(char *)(iVar11 + 0x5e) != '\0') {
          *(undefined1 *)(iVar11 + 0x5e) = 0;
        }
        puVar23 = DAT_0e06b48c;
        *(undefined1 *)((int)DAT_0e06b48c + 9) = 1;
        *(undefined1 *)(puVar23 + 2) = 0;
        *puVar23 = 0;
        *(undefined2 *)(puVar23 + 1) = 0;
        *(undefined1 *)((int)puVar23 + 7) = 1;
LAB_0e06b2d6:
        FUN_0e07381c(8,0xff);
        uVar12 = 1;
        goto LAB_0e06b2e0;
      }
      break;
    case 2:
      if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
      if (DAT_0e06b484[1] != 0) {
        uVar14 = DAT_0e06b484[1] - 1;
        goto LAB_0e06b282;
      }
      break;
    case 3:
      if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
      bVar21 = *DAT_0e06b484;
      bVar19 = local_7e - 1;
      uVar14 = (uint)bVar19;
      DAT_0e06b484[1] = bVar19;
      puVar15 = DAT_0e06b488;
      if (uVar14 < bVar21) {
        uVar1 = *(undefined2 *)(pbVar7 + uVar14 * 4 + 2);
        *DAT_0e06b488 = uVar1;
        uVar2 = *(undefined2 *)(pbVar7 + uVar14 * 4 + 4);
        puVar15[1] = uVar2;
        iVar11 = DAT_0e06b478;
        iVar18 = (uint)*(byte *)(DAT_0e06b478 + 4) * 0xe9 + DAT_0e06b478;
        *(byte *)(iVar18 + 0x40) = bVar19;
        *(undefined2 *)(iVar18 + 0x37) = uVar1;
        *(undefined2 *)(iVar18 + 0x39) = uVar2;
        *(undefined1 *)(iVar18 + 0x5e) = 0;
        FUN_0e068c18();
        iVar11 = (uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11;
        if (*(char *)(iVar11 + 0x5e) != '\0') {
          *(undefined1 *)(iVar11 + 0x5e) = 0;
        }
        goto LAB_0e06b2d6;
      }
      break;
    default:
      goto switchD_0e06b18a_caseD_3;
    case 5:
      if (local_84 == '\x01') {
        FUN_0e068c98(stack0xffffff81 << 8 | stack0xffffff81 >> 8,local_7d << 8 | local_7d >> 8);
      }
      else {
        FUN_0e068cb8();
      }
      goto switchD_0e06b18a_caseD_3;
    case 6:
      if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
      if (DAT_0e06b484[1] + 1 < (uint)*DAT_0e06b484) {
        uVar14 = DAT_0e06b484[1] + 1 & 0xff;
      }
      else {
        uVar14 = 0;
      }
      DAT_0e06b484[1] = (byte)uVar14;
      puVar15 = DAT_0e06b488;
      uVar1 = *(undefined2 *)(pbVar7 + uVar14 * 4 + 2);
      *DAT_0e06b488 = uVar1;
      uVar2 = *(undefined2 *)(pbVar7 + uVar14 * 4 + 4);
      puVar15[1] = uVar2;
      iVar11 = DAT_0e06b478;
      iVar18 = (uint)*(byte *)(DAT_0e06b478 + 4) * 0xe9 + DAT_0e06b478;
      *(byte *)(iVar18 + 0x40) = (byte)uVar14;
      *(undefined2 *)(iVar18 + 0x37) = uVar1;
      *(undefined2 *)(iVar18 + 0x39) = uVar2;
      *(undefined1 *)(iVar18 + 0x5e) = 0;
      FUN_0e068c18();
      iVar11 = (uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11;
      if (*(char *)(iVar11 + 0x5e) != '\0') {
        *(undefined1 *)(iVar11 + 0x5e) = 0;
      }
      *DAT_0e06b490 = 1;
      goto LAB_0e06b3ee;
    case 7:
      if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
      bVar21 = DAT_0e06b484[1];
      if (bVar21 == 0) {
        bVar21 = *DAT_0e06b484;
      }
      bVar21 = bVar21 - 1;
      DAT_0e06b484[1] = bVar21;
      puVar15 = DAT_0e06b488;
      uVar1 = *(undefined2 *)(pbVar7 + (uint)bVar21 * 4 + 2);
      *DAT_0e06b488 = uVar1;
      uVar2 = *(undefined2 *)(pbVar7 + (uint)bVar21 * 4 + 4);
      puVar15[1] = uVar2;
      iVar11 = DAT_0e06b478;
      iVar18 = (uint)*(byte *)(DAT_0e06b478 + 4) * 0xe9 + DAT_0e06b478;
      *(byte *)(iVar18 + 0x40) = bVar21;
      *(undefined2 *)(iVar18 + 0x37) = uVar1;
      *(undefined2 *)(iVar18 + 0x39) = uVar2;
      *(undefined1 *)(iVar18 + 0x5e) = 0;
      FUN_0e068c18();
      iVar11 = (uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11;
      if (*(char *)(iVar11 + 0x5e) != '\0') {
        *(undefined1 *)(iVar11 + 0x5e) = 0;
      }
LAB_0e06b3ee:
      puVar23 = DAT_0e06b48c;
      *(undefined1 *)((int)DAT_0e06b48c + 9) = 1;
      *puVar23 = 0;
      *(undefined1 *)(puVar23 + 2) = 0;
      *(undefined2 *)(puVar23 + 1) = 0;
      *(undefined1 *)((int)puVar23 + 7) = 1;
      FUN_0e07381c(8,0xff);
      FUN_0e070254(1);
      iVar11 = FUN_0e06fff0();
      goto LAB_0e06b40e;
    }
    break;
  case 8:
  case 0xf:
    break;
  case 0xd:
    switch(bVar21) {
    case 1:
      if (local_84 == '\x01') {
        if ((*DAT_0e06b72c != '\0') || (iVar11 = FUN_0e06fff0(), iVar11 == 1)) {
          uVar14 = (uint)*(byte *)(DAT_0e06b730 + 4);
          bVar21 = *(byte *)(DAT_0e06b734 + uVar14);
          if (bVar21 < 2) {
            uVar17 = 2;
            goto LAB_0e06b5cc;
          }
          if (bVar21 < 6) {
            bVar21 = bVar21 + 1;
            goto LAB_0e06b5ae;
          }
        }
LAB_0e06b5ba:
        puVar23 = DAT_0e06b738;
LAB_0e06b5bc:
        *(undefined1 *)((int)puVar23 + 9) = 1;
        *puVar23 = 0;
        *(undefined2 *)(puVar23 + 1) = 0;
        *(undefined1 *)((int)puVar23 + 7) = 1;
      }
      break;
    case 2:
      if (local_84 == '\x01') {
        if (*DAT_0e06b72c == '\0') {
          iVar11 = FUN_0e06fff0();
          if (iVar11 != 1) goto LAB_0e06b5ba;
          uVar14 = (uint)*(byte *)(DAT_0e06b730 + 4);
          uVar25 = (uint)*(byte *)(DAT_0e06b734 + uVar14);
          uVar17 = uVar25;
          if (uVar25 < 3) {
            uVar17 = 3;
          }
          uVar17 = uVar17 - 1 & 0xff;
          bVar26 = uVar25 == uVar17;
        }
        else {
          uVar14 = (uint)*(byte *)(DAT_0e06b730 + 4);
          uVar25 = (uint)*(byte *)(DAT_0e06b734 + uVar14);
          uVar17 = uVar25;
          if (uVar25 < 3) {
            uVar17 = 3;
          }
          uVar17 = uVar17 - 1 & 0xff;
          bVar26 = uVar25 == uVar17;
        }
        if (!bVar26) {
LAB_0e06b5cc:
          iVar11 = DAT_0e06b730;
          *(char *)(DAT_0e06b734 + uVar14) = (char)uVar17;
          *(undefined1 *)(uVar14 * 0xe9 + iVar11 + 0x55) = *(undefined1 *)(DAT_0e06b73c + uVar17);
          FUN_0e06ffb8(5);
          FUN_0e07381c(8,0);
        }
        goto LAB_0e06b5ba;
      }
      break;
    case 3:
      if (local_84 == '\x01') {
        if ((*DAT_0e06b72c != '\0') || (iVar11 = FUN_0e06fff0(), iVar11 == 1)) {
          iVar11 = DAT_0e06b730;
          uVar14 = (uint)*(byte *)(DAT_0e06b730 + 4);
          if (*(byte *)(DAT_0e06b734 + uVar14) - 2 < 4) {
            uVar17 = *(byte *)(DAT_0e06b734 + uVar14) + 1 & 0xff;
          }
          else {
            uVar17 = 2;
          }
          *(char *)(DAT_0e06b734 + uVar14) = (char)uVar17;
          *(undefined1 *)(uVar14 * 0xe9 + iVar11 + 0x55) = *(undefined1 *)(DAT_0e06b73c + uVar17);
          FUN_0e06ffb8(5);
          FUN_0e07381c(8,0);
          FUN_0e070254(8);
        }
        goto LAB_0e06b5ba;
      }
      break;
    case 4:
      if (local_84 == '\x01') {
        if ((*DAT_0e06b72c != '\0') || (iVar11 = FUN_0e06fff0(), iVar11 == 1)) {
          uVar14 = (uint)*(byte *)(DAT_0e06b730 + 4);
          if (*(byte *)(DAT_0e06b734 + uVar14) < 3) {
            uVar17 = 6;
          }
          else {
            bVar21 = *(byte *)(DAT_0e06b734 + uVar14) - 1;
LAB_0e06b5ae:
            uVar17 = (uint)bVar21;
          }
          goto LAB_0e06b5cc;
        }
        goto LAB_0e06b5ba;
      }
    }
    break;
  case 0xe:
    switch(bVar21) {
    case 1:
      if (local_84 == '\x01') {
        iVar11 = *(int *)(DAT_0e06baa4 + 4);
        if (iVar11 != 0) {
          uVar14 = (uint)*(byte *)(DAT_0e06baa8 + 4);
          cVar22 = *(char *)(uVar14 * 0xe9 + DAT_0e06baa8 + 0x5b);
          cVar3 = *DAT_0e06baa4;
          if (*DAT_0e06baac == cVar22) {
LAB_0e06b84e:
            if (cVar3 != '\x01') {
              uVar25 = 0;
LAB_0e06b864:
              uVar17 = uVar25;
              if (cVar3 == '\x02') {
                bVar21 = (char)uVar17 + 1;
                goto LAB_0e06b89a;
              }
              goto LAB_0e06b868;
            }
            uVar17 = 0;
          }
          else if (DAT_0e06baac[1] == cVar22) {
            uVar17 = 1;
            uVar25 = 1;
            if (cVar3 != '\x01') goto LAB_0e06b864;
          }
          else {
            if (DAT_0e06baac[2] != cVar22) goto LAB_0e06b84e;
            if (cVar3 != '\x01') {
LAB_0e06b884:
              uVar17 = 2;
              goto LAB_0e06b868;
            }
            uVar17 = 2;
          }
          if (uVar17 == 0) {
            uVar17 = 1;
          }
          goto LAB_0e06b868;
        }
LAB_0e06b8fe:
        puVar23 = DAT_0e06bab0;
        goto LAB_0e06b5bc;
      }
      break;
    case 2:
      if (local_84 == '\x01') {
        iVar11 = *(int *)(DAT_0e06baa4 + 4);
        if (iVar11 == 0) goto LAB_0e06b8fe;
        cVar22 = *(char *)((uint)*(byte *)(DAT_0e06baa8 + 4) * 0xe9 + DAT_0e06baa8 + 0x5b);
        if (*DAT_0e06baac == cVar22) {
LAB_0e06b906:
          uVar14 = 0;
        }
        else {
          if (DAT_0e06baac[1] == cVar22) {
            bVar21 = 1;
          }
          else if (DAT_0e06baac[2] != cVar22) goto LAB_0e06b906;
          uVar14 = (uint)(byte)(bVar21 - 1);
        }
        *(char *)((uint)*(byte *)(DAT_0e06baa8 + 4) * 0xe9 + DAT_0e06baa8 + 0x5b) =
             DAT_0e06baac[uVar14];
LAB_0e06b8e8:
        if (*(code **)(iVar11 + 0x1b) != (code *)0x0) {
          (**(code **)(iVar11 + 0x1b))();
        }
        FUN_0e07381c(8,0xff);
        FUN_0e070254(7);
        goto LAB_0e06b8fe;
      }
      break;
    case 3:
      if (local_84 == '\x01') {
        iVar18 = *(int *)(DAT_0e06baa4 + 4);
        if (iVar18 != 0) {
          cVar22 = *DAT_0e06baa4;
          if (cVar22 != '\x01') {
            if (cVar22 == '\x02') {
              cVar22 = *(char *)((uint)*(byte *)(DAT_0e06baa8 + 4) * 0xe9 + DAT_0e06baa8 + 0x5b);
              if (*DAT_0e06baac == cVar22) {
                iVar11 = 0;
LAB_0e06b954:
                iVar11 = iVar11 + 1;
              }
              else {
                iVar11 = 1;
                if ((DAT_0e06baac[1] == cVar22) || (iVar11 = 0, DAT_0e06baac[2] != cVar22))
                goto LAB_0e06b954;
              }
              cVar22 = DAT_0e06baac[iVar11];
              uVar20 = 1;
              *(char *)((uint)*(byte *)(DAT_0e06baa8 + 4) * 0xe9 + DAT_0e06baa8 + 0x5b) = cVar22;
              *(undefined1 *)((int)puVar23 + 9) = 1;
              *puVar23 = 0;
              *(undefined2 *)(puVar23 + 1) = 0;
              *(undefined1 *)((int)puVar23 + 7) = 1;
              if (cVar22 == '\x02') {
LAB_0e06b974:
                uVar20 = 3;
              }
              else if (cVar22 == '\x01') {
LAB_0e06b982:
                uVar20 = 2;
              }
LAB_0e06b976:
              *(undefined1 *)((int)puVar23 + 6) = uVar20;
            }
            else {
              if (cVar22 != '\x04') goto LAB_0e06ba0a;
              uVar14 = (uint)*(byte *)(DAT_0e06baa8 + 4);
              iVar24 = uVar14 * 0xe9 + DAT_0e06baa8;
              bVar21 = *(byte *)(iVar24 + 0x5b);
              uVar20 = 1;
              if (bVar21 == 0x87) {
LAB_0e06b99e:
                *(undefined1 *)(iVar24 + 0x5b) = uVar20;
              }
              else {
                if (bVar21 == 0x15) {
                  uVar20 = 0x17;
                  goto LAB_0e06b99e;
                }
                if (bVar21 < 0x16) {
                  if (bVar21 == 1) {
                    uVar20 = 0x13;
                    goto LAB_0e06b99e;
                  }
                  if (bVar21 == 0x13) {
                    *(undefined1 *)(uVar14 * 0xe9 + DAT_0e06baa8 + 0x5b) = 0x15;
                  }
                }
                else if (bVar21 == 0x17) {
                  uVar20 = 0x87;
                  goto LAB_0e06b99e;
                }
              }
              uVar20 = 1;
              *(undefined1 *)((int)puVar23 + 9) = 1;
              *puVar23 = 0;
              *(undefined2 *)(puVar23 + 1) = 0;
              cVar22 = *(char *)(uVar14 * 0xe9 + iVar11 + 0x5b);
              *(undefined1 *)((int)puVar23 + 7) = 1;
              if (cVar22 == '\x17') goto LAB_0e06b974;
              if (cVar22 == '\x15') {
                uVar20 = 5;
                goto LAB_0e06b976;
              }
              if (cVar22 == '\x13') {
                uVar20 = 4;
                goto LAB_0e06b976;
              }
              if (cVar22 == '\x01') goto LAB_0e06b982;
              if (cVar22 == -0x79) goto LAB_0e06b976;
            }
            pcVar16 = *(code **)(iVar18 + 0x1b);
            if (pcVar16 != (code *)0x0) {
              (*pcVar16)();
            }
          }
LAB_0e06ba0a:
          FUN_0e07381c(8,0xff);
          FUN_0e070254(7);
        }
        *(undefined1 *)((int)puVar23 + 9) = 1;
        *puVar23 = 0;
        *(undefined2 *)(puVar23 + 1) = 0;
        *(undefined1 *)((int)puVar23 + 7) = 1;
      }
      break;
    case 4:
      if (local_84 == '\x01') {
        iVar11 = *(int *)(DAT_0e06baa4 + 4);
        if (iVar11 == 0) goto LAB_0e06b8fe;
        uVar14 = (uint)*(byte *)(DAT_0e06baa8 + 4);
        cVar22 = *(char *)(uVar14 * 0xe9 + DAT_0e06baa8 + 0x5b);
        cVar3 = *DAT_0e06baa4;
        if (*DAT_0e06baac == cVar22) {
LAB_0e06ba5e:
          uVar17 = 1;
          if (cVar3 != '\x01') {
            uVar17 = (uint)(cVar3 == '\x02') * 2;
          }
        }
        else if (DAT_0e06baac[1] == cVar22) {
          iVar18 = 1;
          if (cVar3 != '\x01') {
            uVar17 = 1;
            cVar22 = '\x01';
            if (cVar3 != '\x02') goto LAB_0e06b868;
            goto LAB_0e06ba82;
          }
LAB_0e06ba9e:
          uVar17 = iVar18 - 1U & 0xff;
        }
        else {
          if (DAT_0e06baac[2] != cVar22) goto LAB_0e06ba5e;
          if (cVar3 == '\x01') {
            iVar18 = 2;
            goto LAB_0e06ba9e;
          }
          if (cVar3 != '\x02') goto LAB_0e06b884;
          cVar22 = '\x02';
LAB_0e06ba82:
          bVar21 = cVar22 - 1;
LAB_0e06b89a:
          uVar17 = (uint)bVar21;
        }
LAB_0e06b868:
        *(char *)(uVar14 * 0xe9 + DAT_0e06baa8 + 0x5b) = DAT_0e06baac[uVar17];
        goto LAB_0e06b8e8;
      }
    }
    break;
  case 0x10:
    if ((local_84 != '\x01') || (iVar11 = FUN_0e06f0ac((undefined1)local_82,1), iVar11 != 0))
    goto switchD_0e06b18a_caseD_3;
    local_77 = (undefined1)local_82;
    local_76 = cVar22;
    goto LAB_0e06bade;
  case 0x11:
    local_75 = local_7e;
    local_74 = (short)auVar10 << 8 | (ushort)auVar10 >> 8;
    if (local_84 != '\x01') {
      if (local_84 != '\0') goto switchD_0e06b18a_caseD_3;
      uVar12 = 2;
LAB_0e06bb76:
      FUN_0e06f1d0((undefined1)local_82,uVar12);
      goto switchD_0e06b18a_caseD_3;
    }
    local_77 = (undefined1)local_82;
    local_76 = '\x02';
    goto LAB_0e06bb48;
  case 0x12:
    if (local_84 != '\x01') goto switchD_0e06b18a_caseD_3;
    local_75 = local_7e;
    local_74 = (short)auVar10 << 8 | (ushort)auVar10 >> 8;
    iVar11 = FUN_0e06f0ac((undefined1)local_82,3);
    if (iVar11 != 0) {
      uVar12 = 3;
      goto LAB_0e06bb76;
    }
    local_77 = (undefined1)local_82;
    local_76 = '\x03';
LAB_0e06bade:
    local_75 = local_7e;
    local_74 = (short)local_80 << 8 | (ushort)local_80 >> 8;
LAB_0e06bb48:
    local_6c = 0;
    local_72 = local_6c;
    local_70 = local_6c;
    local_6e = local_6c;
    iVar11 = FUN_0e080528(local_74,local_5c);
    if (iVar11 != 0) {
      local_62 = local_5a;
      local_66 = local_1e + 6;
      FUN_0e06f0e0(&local_78);
    }
    goto switchD_0e06b18a_caseD_3;
  case 0x14:
    if (local_84 == '\x01') {
      bVar21 = *(byte *)(iVar6 + 4);
      iVar11 = (uint)bVar21 * 0xe9 + iVar6;
      cVar22 = *(char *)(iVar11 + 0x5d);
      if (*(char *)(iVar11 + 0x59) == '\0') {
        if (cVar22 == '\0') {
          *(undefined1 *)(iVar11 + 0x59) = 1;
        }
      }
      else {
        if (cVar22 != '\0') {
          *(undefined1 *)(iVar11 + 0x59) = 0;
        }
        *(bool *)(iVar11 + 0x5d) = cVar22 == '\0';
      }
      pcVar9 = DAT_0e06b740;
      iVar11 = *(int *)(DAT_0e06b740 + 4);
      if (iVar11 != 0) {
        iVar18 = (uint)bVar21 * 0xe9 + iVar6;
        if (*(char *)(iVar18 + 0x59) == '\0') {
          bVar21 = *(byte *)(iVar18 + 0x55);
          if (bVar21 < 0x20) {
            pcVar16 = *(code **)(iVar11 + 0xf);
            if (pcVar16 != (code *)0x0) {
              uVar12 = 2;
              goto LAB_0e06b76e;
            }
          }
          else if (*DAT_0e06b740 == '\x04') {
            if (bVar21 == 0x20) {
              if (((*(code **)(iVar11 + 7) != (code *)0x0) &&
                  (iVar11 = (**(code **)(iVar11 + 7))(), iVar11 != 6)) &&
                 (pcVar16 = *(code **)(*(int *)(pcVar9 + 4) + 0xf), pcVar16 != (code *)0x0)) {
                uVar12 = 6;
LAB_0e06b76e:
                (*pcVar16)(uVar12);
              }
            }
            else if (bVar21 == 0x40) {
              if (((*(code **)(iVar11 + 7) != (code *)0x0) &&
                  (iVar11 = (**(code **)(iVar11 + 7))(), iVar11 != 7)) &&
                 (pcVar16 = *(code **)(*(int *)(pcVar9 + 4) + 0xf), pcVar16 != (code *)0x0)) {
                uVar12 = 7;
                goto LAB_0e06b76e;
              }
            }
            else if (((bVar21 == 0x80) && (*(code **)(iVar11 + 7) != (code *)0x0)) &&
                    (iVar11 = (**(code **)(iVar11 + 7))(), iVar11 != 4)) {
              iVar11 = *(int *)(pcVar9 + 4);
              goto LAB_0e06b7f2;
            }
          }
          else if (*DAT_0e06b740 == '\x02') {
LAB_0e06b7f2:
            pcVar16 = *(code **)(iVar11 + 0xf);
            if (pcVar16 != (code *)0x0) goto LAB_0e06b710;
          }
        }
        else {
          pcVar16 = *(code **)(iVar11 + 0xf);
          if (*(char *)(iVar18 + 0x5d) == '\0') {
            if (pcVar16 != (code *)0x0) {
              (*pcVar16)(4);
            }
          }
          else if (pcVar16 != (code *)0x0) {
            pcVar16 = *(code **)(iVar11 + 7);
            if (*DAT_0e06b740 == '\x04') {
              if (((pcVar16 == (code *)0x0) || (iVar11 = (*pcVar16)(), iVar11 != 4)) ||
                 ((*(code **)(*(int *)(pcVar9 + 4) + 0xb) != (code *)0x0 &&
                  (iVar11 = (**(code **)(*(int *)(pcVar9 + 4) + 0xb))(), iVar11 != 3)))) {
                pcVar16 = *(code **)(*(int *)(pcVar9 + 4) + 0xf);
LAB_0e06b710:
                uVar12 = 4;
                goto LAB_0e06b76e;
              }
            }
            else if ((pcVar16 == (code *)0x0) || (iVar11 = (*pcVar16)(), iVar11 != 5)) {
              uVar12 = 5;
              pcVar16 = *(code **)(*(int *)(pcVar9 + 4) + 0xf);
              goto LAB_0e06b76e;
            }
          }
        }
      }
      FUN_0e07381c(8,0xff);
      uVar12 = 0xd;
LAB_0e06b2e0:
      FUN_0e070254(uVar12);
    }
  }
  iVar11 = FUN_0e06fff0();
LAB_0e06b40e:
  if (iVar11 != 1) goto switchD_0e06b18a_caseD_3;
LAB_0e06b412:
  FUN_0e06d69c();
  goto switchD_0e06b18a_caseD_3;
LAB_0e06b542:
  iVar11 = iVar11 + 1;
  if (iVar11 == 8) goto LAB_0e06b4ec;
  goto LAB_0e06b538;
}

