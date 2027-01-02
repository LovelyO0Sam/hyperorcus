
void FUN_0e071fe8(void)

{
  undefined2 uVar1;
  int *piVar2;
  byte *pbVar3;
  int iVar4;
  int iVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  undefined4 uVar10;
  undefined4 *puVar11;
  undefined1 uVar12;
  byte bVar13;
  char cVar14;
  ushort uVar15;
  uint extraout_r3;
  undefined4 *puVar16;
  int iVar17;
  undefined1 *puVar18;
  uint uVar19;
  
  iVar5 = DAT_0e072488;
  iVar4 = DAT_0e072484;
  iVar17 = DAT_0e072290;
  puVar18 = DAT_0e072274;
  bVar13 = DAT_0e072274[5];
  if (bVar13 < 0x1e) {
    puVar8 = DAT_0e072490;
    switch(bVar13) {
    case 0:
      uVar19 = (uint)(byte)DAT_0e072274[6];
      *DAT_0e07227c = DAT_0e072274[6];
      if (uVar19 != 0xb0) goto LAB_0e0720b6;
      *(undefined4 *)(DAT_0e072280 + 0xffc) = DAT_0e072284;
      FUN_0e085394(100);
      disableIRQinterrupts();
      do {
        FUN_0e070be8();
        uVar19 = extraout_r3;
LAB_0e0720b6:
        pbVar3 = DAT_0e072288;
        if (uVar19 == 0xa0) {
          bVar13 = *DAT_0e072288;
          iVar17 = FUN_0e06ffc8();
          if ((iVar17 != 2) &&
             ((iVar17 = FUN_0e06ffc8(), iVar17 == 1 || (iVar17 = FUN_0e06ffc8(), iVar17 == 0)))) {
            thunk_EXT_FUN_230005a0();
          }
          if ((bVar13 < 2) || (bVar13 == 5)) {
            iVar17 = FUN_0e07ea68(0x10);
            *(undefined4 *)(iVar17 + 4) = *(undefined4 *)pbVar3;
            *(undefined4 *)(iVar17 + 8) = *(undefined4 *)(pbVar3 + 4);
            *(byte *)(iVar17 + 0xc) = pbVar3[8];
            FUN_0e0857d0(DAT_0e071fd0,iVar17);
            FUN_0e085e8c(iVar17);
            piVar2 = DAT_0e071fd4;
            if (*DAT_0e071fd4 == 0) {
              FUN_0e07dc50(DAT_0e071fe0,DAT_0e071fdc,0x400,DAT_0e071fd8,0,0,0,0xfffffff2,0);
              FUN_0e0859ec(DAT_0e071fe0,DAT_0e071fe4);
              FUN_0e07e31c(DAT_0e071fe0);
              *piVar2 = 1;
            }
          }
          return;
        }
        if (uVar19 != 0xc0) {
          return;
        }
        cVar14 = puVar18[7];
        puVar18 = (undefined1 *)0x0;
      } while (cVar14 == '\0');
      if (cVar14 != '\x01') {
        if (cVar14 == '\x02') {
          FUN_0e07db68(DAT_0e0737a4 + -0x140,DAT_0e0737a4,0x186a,0);
          return;
        }
        if (cVar14 == '\x03') {
          FUN_0e073870();
          return;
        }
        return;
      }
      FUN_0e0885fc(DAT_0e072290,DAT_0e07228c,0x2d0);
      FUN_0e068e04();
      *DAT_0e072294 = 1;
LAB_0e0720e8:
      uVar7 = 8;
      goto LAB_0e0720ec;
    case 2:
      uVar12 = DAT_0e072274[3];
      puVar6 = DAT_0e07229c;
      puVar8 = DAT_0e072298;
      goto LAB_0e07211c;
    case 5:
      bVar13 = DAT_0e072274[6];
      if ((uint)*(byte *)(DAT_0e072290 + 4) != bVar13 - 1) {
        if (2 < bVar13) {
          bVar13 = 3;
        }
        *(byte *)(DAT_0e072290 + 4) = bVar13 - 1;
        FUN_0e0737f4(8,0);
        FUN_0e070b80(3);
      }
      puVar8 = DAT_0e0722a8;
      *(undefined1 *)((int)DAT_0e0722a8 + 9) = 1;
      *puVar8 = 0;
      *(undefined2 *)(puVar8 + 1) = 0;
      *(undefined1 *)((int)puVar8 + 7) = 1;
      *(char *)((int)puVar8 + 6) = *(char *)(iVar17 + 4) + '\x01';
      return;
    case 6:
      bVar13 = DAT_0e072274[6];
      if (bVar13 != 0) {
        if (2 < bVar13) {
          bVar13 = 3;
        }
        *(byte *)(DAT_0e072484 + 5) = bVar13;
        goto LAB_0e0720e8;
      }
      goto LAB_0e0722c4;
    case 7:
      if ((byte)DAT_0e072274[6] != 0) {
        *(ushort *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 0x10) =
             *(ushort *)(DAT_0e072274 + 7) << 8 | *(ushort *)(DAT_0e072274 + 7) >> 8;
        FUN_0e0737f4(8,0);
        iVar17 = FUN_0e06ffc8();
        if (iVar17 != 1) {
          return;
        }
        if (*(short *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x10) == -1) {
          FUN_0e06d510();
          return;
        }
LAB_0e07224e:
        FUN_0e06d678();
        return;
      }
LAB_0e0722c4:
      uVar12 = 0xa2;
      goto LAB_0e0722c6;
    case 8:
      if ((byte)DAT_0e072274[6] != 0) {
        *(undefined1 *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 7) = DAT_0e072274[7];
        FUN_0e0737f4(8,0);
        FUN_0e06c108();
        return;
      }
      break;
    case 0xb:
      if (DAT_0e072274[6] != '\x01') {
        return;
      }
      *(undefined1 *)(DAT_0e07248c + 0x45) = DAT_0e072274[7];
      goto LAB_0e0723a8;
    case 0xd:
      if ((byte)DAT_0e072274[6] != 0) {
        uVar19 = (byte)DAT_0e072274[6] - 1;
        iVar17 = uVar19 * 0xe9 + 6;
        FUN_0e0885fc(DAT_0e072290 + iVar17,DAT_0e07228c + iVar17);
        FUN_0e070ac0(uVar19 & 0xffff,uVar19 * 0x12 + DAT_0e0722ac);
        FUN_0e0737f4(8,0);
        if ((byte)puVar18[6] < 4) {
          FUN_0e068e64(puVar18[6] - 1);
        }
        FUN_0e070b80(3);
        return;
      }
      break;
    case 0xe:
      if (DAT_0e072274[6] != '\0') {
        iVar17 = FUN_0e070ac0(DAT_0e072274[6],DAT_0e0722b0,DAT_0e072274[7]);
        if (iVar17 == 0) {
          *puVar18 = 0xa2;
        }
        iVar17 = FUN_0e06ffc8();
        if (iVar17 != 1) {
          return;
        }
        goto LAB_0e07224e;
      }
      break;
    case 0x15:
      uVar12 = DAT_0e072274[3];
      puVar6 = DAT_0e072494;
      goto LAB_0e07211c;
    case 0x19:
      if ((byte)DAT_0e072274[6] != 0) {
        iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072290;
        uVar7 = 8;
        *(undefined1 *)(iVar17 + 0x14) = DAT_0e072274[7];
        *(ushort *)(iVar17 + 0x15) = *(ushort *)(puVar18 + 8) << 8 | *(ushort *)(puVar18 + 8) >> 8;
LAB_0e07215c:
        FUN_0e0737f4(uVar7,0);
      }
      goto LAB_0e072160;
    case 0x1a:
      if ((byte)DAT_0e072274[6] != 0) {
        iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484;
        *(undefined1 *)(iVar17 + 0x17) = DAT_0e072274[7];
        *(undefined1 *)(iVar17 + 0x18) = puVar18[8];
        goto LAB_0e0720e8;
      }
      break;
    case 0x1b:
      if ((byte)DAT_0e072274[6] != 0) {
        *(undefined1 *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 0x1b) = DAT_0e072274[7];
        goto LAB_0e0720e8;
      }
      break;
    case 0x1c:
      if ((byte)DAT_0e072274[6] != 0) {
        iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484;
        *(undefined1 *)(iVar17 + 0x19) = DAT_0e072274[7];
        *(undefined1 *)(iVar17 + 0x1a) = puVar18[8];
        goto LAB_0e0720e8;
      }
      break;
    case 0x1d:
      uVar12 = DAT_0e072274[3];
      puVar6 = DAT_0e072498;
LAB_0e07211c:
      FUN_0e0885fc(puVar6,puVar8,uVar12);
LAB_0e0723a8:
      uVar7 = 4;
LAB_0e0720ec:
      FUN_0e0737f4(uVar7,0);
      return;
    }
    goto switchD_0e071ff6_caseD_1;
  }
  if (0x1d < (bVar13 ^ 0x80)) goto switchD_0e071ff6_caseD_1;
  switch(bVar13) {
  case 0x80:
    bVar13 = *DAT_0e07227c;
    goto LAB_0e072110;
  case 0x81:
    *(undefined2 *)(DAT_0e072274 + 6) = 0;
    *(undefined4 *)(puVar18 + 8) = DAT_0e072278;
    cVar14 = '\x06';
    goto LAB_0e072094;
  case 0x82:
    puVar9 = DAT_0e07229c + 5;
    puVar8 = DAT_0e072298;
    puVar6 = DAT_0e07229c;
    do {
      puVar16 = puVar6 + 1;
      puVar11 = puVar8 + 1;
      *puVar8 = *puVar6;
      puVar8 = puVar11;
      puVar6 = puVar16;
    } while (puVar16 != puVar9);
    *(undefined2 *)puVar11 = *(undefined2 *)puVar16;
    cVar14 = '\x16';
    goto LAB_0e072094;
  case 0x83:
    iVar17 = FUN_0e069ac4();
    if ((iVar17 != 0) && (bVar13 = *DAT_0e0722a0, bVar13 < 0x65)) {
      puVar18[6] = *DAT_0e0722a4;
LAB_0e07219a:
      puVar18[7] = bVar13;
      cVar14 = '\x02';
      goto LAB_0e072094;
    }
    break;
  case 0x85:
    bVar13 = *(char *)(DAT_0e072290 + 4) + 1;
    goto LAB_0e072110;
  case 0x86:
    bVar13 = *(byte *)(DAT_0e072484 + 5);
LAB_0e072110:
    DAT_0e072274[6] = bVar13;
    cVar14 = '\x01';
    goto LAB_0e072094;
  case 0x87:
    if ((byte)DAT_0e072274[6] == 0) goto LAB_0e0722c4;
    uVar15 = *(ushort *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 0x10);
    DAT_0e072274[7] = (char)(uVar15 >> 8);
LAB_0e072328:
    puVar18[8] = (char)uVar15;
    cVar14 = '\x03';
    goto LAB_0e072094;
  case 0x88:
    if ((byte)DAT_0e072274[6] != 0) {
      bVar13 = *(byte *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 7);
      goto LAB_0e07219a;
    }
    break;
  case 0x8a:
    DAT_0e072274[6] = (char)*(undefined4 *)(DAT_0e072488 + 0x10);
    puVar18[7] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 8);
    puVar18[8] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 0x10);
    puVar18[9] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 0x18);
    if (*(char *)(DAT_0e07248c + 0x45) == '\0') {
      uVar7 = 4;
      *(undefined1 *)(DAT_0e07248c + 0x45) = 1;
      goto LAB_0e07215c;
    }
    goto LAB_0e072160;
  case 0x8e:
    if (DAT_0e072274[6] != '\0') {
      iVar17 = FUN_0e070b20(DAT_0e072274[6],DAT_0e072288 + 1);
      if (iVar17 == 0) {
        *puVar18 = 0xa2;
      }
      cVar14 = puVar18[7] + '\x02';
      goto LAB_0e072094;
    }
    break;
  case 0x95:
    FUN_0e0885fc(DAT_0e072490,DAT_0e072494,DAT_0e072274[3]);
    cVar14 = '\b';
    goto LAB_0e072094;
  case 0x99:
    iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072290;
    DAT_0e072274[7] = *(undefined1 *)(iVar17 + 0x14);
    uVar1 = *(undefined2 *)(iVar17 + 0x15);
    puVar18[8] = (char)((ushort)uVar1 >> 8);
    puVar18[9] = (char)uVar1;
LAB_0e072160:
    cVar14 = '\x04';
    goto LAB_0e072094;
  case 0x9a:
    if ((byte)DAT_0e072274[6] != 0) {
      iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484;
      uVar15 = (ushort)*(byte *)(iVar17 + 0x18);
      DAT_0e072274[7] = *(undefined1 *)(iVar17 + 0x17);
      goto LAB_0e072328;
    }
    break;
  case 0x9b:
    if ((byte)DAT_0e072274[6] != 0) {
      bVar13 = *(byte *)(((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484 + 0x1b);
      goto LAB_0e07219a;
    }
    break;
  case 0x9c:
    if ((byte)DAT_0e072274[6] != 0) {
      iVar17 = ((byte)DAT_0e072274[6] - 1) * 0xe9 + DAT_0e072484;
      uVar15 = (ushort)*(byte *)(iVar17 + 0x1a);
      DAT_0e072274[7] = *(undefined1 *)(iVar17 + 0x19);
      goto LAB_0e072328;
    }
    break;
  case 0x9d:
    puVar9 = DAT_0e072498 + 8;
    puVar8 = DAT_0e072490;
    puVar6 = DAT_0e072498;
    do {
      uVar7 = *puVar6;
      uVar10 = puVar6[1];
      puVar6 = puVar6 + 2;
      *puVar8 = uVar7;
      puVar8[1] = uVar10;
      puVar8 = puVar8 + 2;
    } while (puVar6 != puVar9);
    cVar14 = ' ';
LAB_0e072094:
    puVar18[3] = cVar14;
    return;
  }
switchD_0e071ff6_caseD_1:
  uVar12 = 0xa3;
LAB_0e0722c6:
  *puVar18 = uVar12;
  return;
}

