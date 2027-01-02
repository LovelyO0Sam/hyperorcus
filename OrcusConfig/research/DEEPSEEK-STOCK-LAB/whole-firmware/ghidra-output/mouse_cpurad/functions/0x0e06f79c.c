
/* WARNING: Removing unreachable block (ram,0x0e06fe52) */

void FUN_0e06f79c(void)

{
  char cVar1;
  bool bVar2;
  bool bVar3;
  undefined1 *puVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  uint uVar7;
  int iVar8;
  byte *pbVar9;
  uint *puVar10;
  bool bVar11;
  byte extraout_r1;
  int extraout_r1_00;
  char cVar12;
  char cVar13;
  char *pcVar14;
  uint uVar15;
  byte bVar16;
  int iVar17;
  uint uVar18;
  uint uVar19;
  char *pcVar20;
  char *pcVar21;
  byte *pbVar22;
  byte *pbVar23;
  bool bVar24;
  bool bVar25;
  undefined1 uVar26;
  uint local_84;
  ushort local_76;
  byte local_74;
  undefined1 local_73 [2];
  byte bStack_71;
  byte local_70;
  undefined1 local_6c;
  undefined1 uStack_6b;
  undefined1 local_6a [70];
  
  pcVar21 = DAT_0e06fa34;
  uVar18 = 0;
  bVar25 = false;
  bVar24 = false;
  local_84 = 0;
  bVar2 = false;
  bVar3 = false;
  pcVar20 = DAT_0e06fa34;
  pbVar22 = DAT_0e06fa38;
  do {
    if ((*pcVar20 == '\0') ||
       ((*(int *)(pcVar21 + uVar18 * 0x1a + 6) != 0 &&
        (iVar8 = *(int *)(pcVar21 + uVar18 * 0x1a + 6) + -1,
        *(int *)(pcVar21 + uVar18 * 0x1a + 6) = iVar8, iVar8 != 0)))) goto LAB_0e06f868;
    *(uint *)(pcVar21 + uVar18 * 0x1a + 6) = (uint)*(byte *)(DAT_0e06fa3c + 0x18);
    cVar13 = pcVar20[2];
    if (*(uint *)(pcVar21 + uVar18 * 0x1a + 0x16) <= *(uint *)(pcVar21 + uVar18 * 0x1a + 10)) {
      if (cVar13 == '\x01') {
        cVar13 = pcVar20[3];
        if ((cVar13 == '\0') || (pcVar20[3] = cVar13 + -1, cVar13 == '\x01')) {
LAB_0e06fa04:
          FUN_0e06f134(pcVar20[1]);
          local_84 = uVar18 & 0xff;
          bVar25 = true;
          goto LAB_0e06f868;
        }
      }
      else if (cVar13 != '\x02') {
        if (cVar13 != '\x03') {
          if (cVar13 != '\x04') goto LAB_0e06f868;
          goto LAB_0e06fa04;
        }
        pcVar21[uVar18 * 0x1a + 10] = '\0';
        pcVar21[uVar18 * 0x1a + 0xb] = '\0';
        pcVar21[uVar18 * 0x1a + 0xc] = '\0';
        pcVar21[uVar18 * 0x1a + 0xd] = '\0';
        iVar8 = *(int *)(pcVar21 + uVar18 * 0x1a + 0x12);
        goto LAB_0e06fa72;
      }
      pcVar21[uVar18 * 0x1a + 10] = '\0';
      pcVar21[uVar18 * 0x1a + 0xb] = '\0';
      pcVar21[uVar18 * 0x1a + 0xc] = '\0';
      pcVar21[uVar18 * 0x1a + 0xd] = '\0';
      *(undefined4 *)(pcVar21 + uVar18 * 0x1a + 0xe) =
           *(undefined4 *)(pcVar21 + uVar18 * 0x1a + 0x12);
      goto LAB_0e06f868;
    }
    if (cVar13 == '\x04') {
      if (pcVar20[3] == '\0') goto LAB_0e06f868;
      pcVar20[3] = pcVar20[3] + -1;
    }
    FUN_0e06f244(*(undefined4 *)(pcVar21 + uVar18 * 0x1a + 0xe),&local_74);
    uVar6 = DAT_0e06fe98;
    uVar5 = DAT_0e06fdac;
    puVar4 = DAT_0e06fda8;
    iVar8 = DAT_0e06fd98;
    switch(local_74) {
    case 1:
      uVar19 = 0;
      puVar10 = DAT_0e06fdb0;
      pcVar14 = DAT_0e06fda4;
      do {
        if (((int)(uint)local_73[0] >> (uVar19 & 0xff) & 1U) == 0) {
          uVar7 = ~(1 << (uVar19 & 0xff));
          *puVar10 = *puVar10 & uVar7;
          if (((int)(uint)pbVar22[8] >> (uVar19 & 0xff) & 1U) != 0) {
            cVar13 = *pcVar14;
            pbVar22[8] = pbVar22[8] & (byte)uVar7;
            if (cVar13 != '\0') {
              cVar13 = cVar13 + -1;
              goto LAB_0e06fcaa;
            }
          }
        }
        else {
          puVar10 = (uint *)FUN_0e0804ac();
          if (((int)(uint)pbVar22[8] >> (uVar19 & 0xff) & 1U) == 0) {
            cVar13 = *pcVar14;
            pbVar22[8] = pbVar22[8] | extraout_r1;
            if (cVar13 != -1) {
              cVar13 = cVar13 + '\x01';
LAB_0e06fcaa:
              *pcVar14 = cVar13;
            }
          }
        }
        uVar19 = uVar19 + 1;
        pcVar14 = pcVar14 + 1;
      } while (uVar19 != 5);
      *(int *)(pcVar21 + uVar18 * 0x1a + 10) = *(int *)(pcVar21 + uVar18 * 0x1a + 10) + 2;
      *(int *)(pcVar21 + uVar18 * 0x1a + 0xe) = *(int *)(pcVar21 + uVar18 * 0x1a + 0xe) + 2;
      bVar2 = true;
      goto LAB_0e06f868;
    case 2:
      uVar19 = (uint)local_73[0];
      pbVar9 = DAT_0e06fd90;
      bVar16 = local_74;
      do {
        pbVar9 = pbVar9 + 1;
        if (*pbVar9 == uVar19) {
          bVar3 = true;
          goto LAB_0e06fadc;
        }
        bVar16 = bVar16 + 1;
      } while (bVar16 != 8);
      if (!bVar3) {
        iVar8 = 2;
        pbVar9 = DAT_0e06fd90;
LAB_0e06faa4:
        pbVar9 = pbVar9 + 1;
        if (*pbVar9 != 0) goto LAB_0e06fad6;
        *(byte *)(DAT_0e06fd94 + iVar8 + 8) = local_73[0];
        iVar17 = DAT_0e06fd98 + uVar18 * 9;
        if (*(char *)(iVar17 + iVar8) == '\0') {
          *(byte *)(iVar17 + iVar8) = local_73[0];
          if (*(char *)(DAT_0e06fd9c + uVar19) != -1) {
            *(char *)(DAT_0e06fd9c + uVar19) = *(char *)(DAT_0e06fd9c + uVar19) + '\x01';
          }
        }
        bVar3 = false;
LAB_0e06fac0:
        bVar24 = true;
        break;
      }
      break;
    case 3:
      iVar17 = 2;
      uVar19 = (uint)local_73[0];
      pbVar9 = DAT_0e06fd90;
      do {
        pbVar9 = pbVar9 + 1;
        if (*pbVar9 == uVar19) {
          *(undefined1 *)(DAT_0e06fd94 + iVar17 + 8) = 0;
          iVar8 = uVar18 * 9 + iVar8;
          if (*(char *)(iVar8 + iVar17) != '\0') {
            *(undefined1 *)(iVar8 + iVar17) = 0;
            if (*(char *)(DAT_0e06fd9c + uVar19) != '\0') {
              *(char *)(DAT_0e06fd9c + uVar19) = *(char *)(DAT_0e06fd9c + uVar19) + -1;
            }
          }
          goto LAB_0e06fac0;
        }
        iVar17 = iVar17 + 1;
      } while (iVar17 != 8);
      break;
    case 4:
    case 5:
      DAT_0e06fda8[1] = local_73[0];
      *puVar4 = 2;
      FUN_0e0804ac(uVar5);
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + extraout_r1_00;
      iVar8 = *(int *)(pcVar14 + 0xe) + extraout_r1_00;
      goto LAB_0e06fc1a;
    case 6:
      *DAT_0e06fda8 = 1;
      uVar5 = DAT_0e06fdac;
      puVar4[1] = local_73[0];
      puVar4[2] = local_73[1];
      FUN_0e0804ac(uVar5,4);
      goto LAB_0e06fc3a;
    case 7:
      *DAT_0e06fda8 = 1;
      puVar4[1] = local_73[0];
      puVar4[2] = local_73[1];
LAB_0e06fc3a:
      pcVar14 = pcVar21 + uVar18 * 0x1a;
LAB_0e06fc40:
      *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + 3;
      iVar8 = *(int *)(pcVar14 + 0xe) + 3;
      goto LAB_0e06fc1a;
    case 8:
      *DAT_0e06fe94 = (ushort)local_73[1] + *DAT_0e06fe94 + (ushort)local_73[0] * 0x100;
      *DAT_0e06fe9c = (ushort)local_70 + *DAT_0e06fe9c + (ushort)bStack_71 * 0x100;
      FUN_0e0804ac(uVar6,0x20);
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + 5;
      iVar8 = *(int *)(pcVar14 + 0xe) + 5;
      goto LAB_0e06fc1a;
    case 9:
      uVar7 = (uint)*(byte *)(DAT_0e06fd94 + 8);
      uVar19 = 0;
      bVar11 = false;
      pcVar14 = DAT_0e06fda0;
      do {
        if (((int)(uint)local_73[0] >> (uVar19 & 0xff)) << 0x1f < 0) {
          uVar15 = 1 << (uVar19 & 0xff);
          if (((int)(uint)*pbVar22 >> (uVar19 & 0xff) & 1U) == 0) {
            *pbVar22 = *pbVar22 | (byte)uVar15;
            if (*pcVar14 != -1) {
              *pcVar14 = *pcVar14 + '\x01';
            }
          }
          uVar7 = uVar7 | uVar15 & 0xff;
          bVar11 = true;
          bVar24 = true;
        }
        uVar26 = (undefined1)uVar7;
        uVar19 = uVar19 + 1;
        pcVar14 = pcVar14 + 1;
      } while (uVar19 != 8);
      if (bVar11) {
LAB_0e06fb82:
        *(undefined1 *)(DAT_0e06fd94 + 8) = uVar26;
      }
      break;
    case 10:
      uVar7 = (uint)*(byte *)(DAT_0e06fd94 + 8);
      uVar19 = 0;
      bVar11 = false;
      pcVar14 = DAT_0e06fda4;
      do {
        if (((int)(uint)local_73[0] >> (uVar19 & 0xff)) << 0x1f < 0) {
          uVar15 = ~(1 << (uVar19 & 0xff));
          if (((int)(uint)*pbVar22 >> (uVar19 & 0xff) & 1U) != 0) {
            *pbVar22 = *pbVar22 & (byte)uVar15;
            if (*pcVar14 != '\0') {
              *pcVar14 = *pcVar14 + -1;
            }
          }
          uVar7 = uVar7 & uVar15 & 0xff;
          bVar11 = true;
          bVar24 = true;
        }
        uVar26 = (undefined1)uVar7;
        uVar19 = uVar19 + 1;
        pcVar14 = pcVar14 + 1;
      } while (uVar19 != 8);
      if (bVar11) goto LAB_0e06fb82;
      break;
    default:
      FUN_0e06f134(pcVar20[1]);
      goto LAB_0e06f868;
    case 0x10:
      *DAT_0e06fdb4 = local_73[0];
      FUN_0e0804ac(uVar5,0x10);
      break;
    case 0x20:
      *(uint *)(pcVar21 + uVar18 * 0x1a + 6) =
           *(int *)(pcVar21 + uVar18 * 0x1a + 6) + (uint)local_73[0];
      *(int *)(pcVar21 + uVar18 * 0x1a + 10) = *(int *)(pcVar21 + uVar18 * 0x1a + 10) + 2;
      iVar8 = *(int *)(pcVar21 + uVar18 * 0x1a + 0xe) + 2;
LAB_0e06fa72:
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      goto LAB_0e06fa78;
    case 0x21:
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      *(uint *)(pcVar14 + 6) =
           *(int *)(pcVar14 + 6) + (((ushort)local_73 & 0xff) << 8 | (uint)((ushort)local_73 >> 8));
      goto LAB_0e06fc40;
    case 0x22:
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      *(uint *)(pcVar14 + 6) =
           ((uint)local_73[1] << 8 | (uint)local_73[0] << 0x10 | (uint)bStack_71) +
           *(int *)(pcVar14 + 6);
      *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + 4;
      iVar8 = *(int *)(pcVar14 + 0xe) + 4;
      goto LAB_0e06fa78;
    case 0x23:
      pcVar14 = pcVar21 + uVar18 * 0x1a;
      *(uint *)(pcVar14 + 6) =
           ((stack0xffffff8e & 0xff) << 8 | (uint)(stack0xffffff8e >> 8) |
           (uint)CONCAT11(local_73[0],local_73[0]) << 0x10) + *(int *)(pcVar14 + 6);
      *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + 5;
      iVar8 = *(int *)(pcVar14 + 0xe) + 5;
LAB_0e06fa78:
      *(int *)(pcVar14 + 0xe) = iVar8;
      goto LAB_0e06f868;
    }
LAB_0e06fadc:
    pcVar14 = pcVar21 + uVar18 * 0x1a;
    *(int *)(pcVar14 + 10) = *(int *)(pcVar14 + 10) + 2;
    iVar8 = *(int *)(pcVar14 + 0xe) + 2;
LAB_0e06fc1a:
    *(int *)(pcVar14 + 0xe) = iVar8;
LAB_0e06f868:
    pbVar9 = DAT_0e06fa38;
    uVar18 = uVar18 + 1;
    pcVar20 = pcVar20 + 0x1a;
    pbVar22 = pbVar22 + 9;
  } while (uVar18 != 0x1e);
  if (bVar25) {
    if (DAT_0e06fa38[local_84 * 9 + 8] != 0) {
      uVar18 = 0;
      pcVar21 = DAT_0e06fa40;
      do {
        if (((int)(uint)pbVar9[local_84 * 9 + 8] >> (uVar18 & 0xff)) << 0x1f < 0) {
          cVar13 = *pcVar21;
          uVar19 = ~(1 << (uVar18 & 0xff));
          if (cVar13 == '\0') {
            *DAT_0e06fea0 = *DAT_0e06fea0 & uVar19;
LAB_0e06f8c6:
            bVar2 = true;
          }
          else {
            *pcVar21 = cVar13 + -1;
            if (cVar13 == '\x01') {
              *DAT_0e06fa44 = *DAT_0e06fa44 & uVar19;
              goto LAB_0e06f8c6;
            }
          }
          pbVar9[local_84 * 9 + 8] = pbVar9[local_84 * 9 + 8] & (byte)uVar19;
        }
        uVar18 = uVar18 + 1;
        pcVar21 = pcVar21 + 1;
      } while (uVar18 != 5);
    }
    iVar8 = DAT_0e06fa48;
    if (pbVar9[local_84 * 9] != 0) {
      uVar18 = 0;
      bVar25 = false;
      uVar19 = (uint)*(byte *)(DAT_0e06fa48 + 8);
      pcVar21 = DAT_0e06fa4c;
      do {
        if ((((int)uVar19 >> (uVar18 & 0xff)) << 0x1f < 0) &&
           (bVar16 = pbVar9[local_84 * 9], ((int)(uint)bVar16 >> (uVar18 & 0xff)) << 0x1f < 0)) {
          uVar7 = ~(1 << (uVar18 & 0xff));
          cVar13 = *pcVar21;
          if ((cVar13 == '\0') || (*pcVar21 = cVar13 + -1, cVar13 == '\x01')) {
            uVar19 = uVar19 & uVar7 & 0xff;
            bVar25 = true;
            bVar24 = true;
          }
          pbVar9[local_84 * 9] = bVar16 & (byte)uVar7;
        }
        uVar18 = uVar18 + 1;
        pcVar21 = pcVar21 + 1;
      } while (uVar18 != 8);
      if (bVar25) {
        *(char *)(iVar8 + 8) = (char)uVar19;
      }
    }
    cVar13 = '\x06';
    pcVar21 = DAT_0e06fa54;
    pbVar22 = DAT_0e06fa50;
    do {
      pbVar22 = pbVar22 + 1;
      if (*pbVar22 != 0) {
        cVar12 = '\x06';
        pbVar23 = pbVar9 + local_84 * 9 + 1;
        do {
          pbVar23 = pbVar23 + 1;
          if (*pbVar23 == *pbVar22) {
            cVar1 = *pcVar21;
            if ((cVar1 == '\0') || (*pcVar21 = cVar1 + -1, cVar1 == '\x01')) {
              *pbVar22 = 0;
              bVar24 = true;
            }
            *pbVar23 = 0;
          }
          cVar12 = cVar12 + -1;
        } while (cVar12 != '\0');
      }
      cVar13 = cVar13 + -1;
      pcVar21 = pcVar21 + 1;
    } while (cVar13 != '\0');
  }
  if (bVar2) {
    local_76 = (ushort)*DAT_0e06fa58 | (ushort)*DAT_0e06fa44;
    iVar8 = FUN_0e06ffc8();
    if (iVar8 == 1) {
      iVar8 = thunk_FUN_23003f48();
      if (iVar8 != 7) {
        local_6a[0] = (undefined1)local_76;
        thunk_FUN_23003fd0(7,&local_6c);
        FUN_0e06d678();
      }
    }
    else {
      iVar8 = FUN_0e06ffc8();
      if (iVar8 == 0) {
        FUN_0e06df88(2,&local_76,1);
      }
    }
  }
  if (bVar24) {
    iVar8 = FUN_0e06ffc8();
    if (iVar8 == 1) {
      iVar8 = thunk_FUN_23003f48();
      if (iVar8 != 7) {
        FUN_0e0706f8(local_6a,3);
        local_6c = 8;
        thunk_FUN_23003fd0(3,&local_6c);
        FUN_0e06d678();
      }
    }
    else {
      iVar8 = FUN_0e06ffc8();
      if (iVar8 == 0) {
        FUN_0e0706f8(&uStack_6b,3);
        local_6c = 3;
        FUN_0e06df88(6,&uStack_6b,8);
      }
    }
  }
  return;
LAB_0e06fad6:
  iVar8 = iVar8 + 1;
  if (iVar8 == 8) goto LAB_0e06fadc;
  goto LAB_0e06faa4;
}

