
void FUN_0e072010(void)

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
  
  iVar5 = DAT_0e0724b0;
  iVar4 = DAT_0e0724ac;
  iVar17 = DAT_0e0722b8;
  puVar18 = DAT_0e07229c;
  bVar13 = DAT_0e07229c[5];
  if (bVar13 < 0x1e) {
    puVar8 = DAT_0e0724b8;
    switch(bVar13) {
    case 0:
      uVar19 = (uint)(byte)DAT_0e07229c[6];
      *DAT_0e0722a4 = DAT_0e07229c[6];
      if (uVar19 != 0xb0) goto LAB_0e0720de;
      *(undefined4 *)(DAT_0e0722a8 + 0xffc) = DAT_0e0722ac;
      FUN_0e085400(100);
      disableIRQinterrupts();
      do {
        FUN_0e070c10();
        uVar19 = extraout_r3;
LAB_0e0720de:
        pbVar3 = DAT_0e0722b0;
        if (uVar19 == 0xa0) {
          bVar13 = *DAT_0e0722b0;
          iVar17 = FUN_0e06fff0();
          if ((iVar17 != 2) &&
             ((iVar17 = FUN_0e06fff0(), iVar17 == 1 || (iVar17 = FUN_0e06fff0(), iVar17 == 0)))) {
            thunk_EXT_FUN_230005a0();
          }
          if ((bVar13 < 2) || (bVar13 == 5)) {
            iVar17 = FUN_0e07eaa0(0x10);
            *(undefined4 *)(iVar17 + 4) = *(undefined4 *)pbVar3;
            *(undefined4 *)(iVar17 + 8) = *(undefined4 *)(pbVar3 + 4);
            *(byte *)(iVar17 + 0xc) = pbVar3[8];
            FUN_0e08583c(DAT_0e071ff8,iVar17);
            FUN_0e085ef8(iVar17);
            piVar2 = DAT_0e071ffc;
            if (*DAT_0e071ffc == 0) {
              FUN_0e07dc88(DAT_0e072008,DAT_0e072004,0x400,DAT_0e072000,0,0,0,0xfffffff2,0);
              FUN_0e085a58(DAT_0e072008,DAT_0e07200c);
              FUN_0e07e354(DAT_0e072008);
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
          FUN_0e07dba0(DAT_0e0737cc + -0x140,DAT_0e0737cc,0x186a,0);
          return;
        }
        if (cVar14 == '\x03') {
          FUN_0e073898();
          return;
        }
        return;
      }
      FUN_0e088668(DAT_0e0722b8,DAT_0e0722b4,0x2d0);
      FUN_0e068e04();
      *DAT_0e0722bc = 1;
LAB_0e072110:
      uVar7 = 8;
      goto LAB_0e072114;
    case 2:
      uVar12 = DAT_0e07229c[3];
      puVar6 = DAT_0e0722c4;
      puVar8 = DAT_0e0722c0;
      goto LAB_0e072144;
    case 5:
      bVar13 = DAT_0e07229c[6];
      if ((uint)*(byte *)(DAT_0e0722b8 + 4) != bVar13 - 1) {
        if (2 < bVar13) {
          bVar13 = 3;
        }
        *(byte *)(DAT_0e0722b8 + 4) = bVar13 - 1;
        FUN_0e07381c(8,0);
        FUN_0e070ba8(3);
      }
      puVar8 = DAT_0e0722d0;
      *(undefined1 *)((int)DAT_0e0722d0 + 9) = 1;
      *puVar8 = 0;
      *(undefined2 *)(puVar8 + 1) = 0;
      *(undefined1 *)((int)puVar8 + 7) = 1;
      *(char *)((int)puVar8 + 6) = *(char *)(iVar17 + 4) + '\x01';
      return;
    case 6:
      bVar13 = DAT_0e07229c[6];
      if (bVar13 != 0) {
        if (2 < bVar13) {
          bVar13 = 3;
        }
        *(byte *)(DAT_0e0724ac + 5) = bVar13;
        goto LAB_0e072110;
      }
      goto LAB_0e0722ec;
    case 7:
      if ((byte)DAT_0e07229c[6] != 0) {
        *(ushort *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 0x10) =
             *(ushort *)(DAT_0e07229c + 7) << 8 | *(ushort *)(DAT_0e07229c + 7) >> 8;
        FUN_0e07381c(8,0);
        iVar17 = FUN_0e06fff0();
        if (iVar17 != 1) {
          return;
        }
        if (*(short *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x10) == -1) {
          FUN_0e06d544();
          return;
        }
LAB_0e072276:
        FUN_0e06d69c();
        return;
      }
LAB_0e0722ec:
      uVar12 = 0xa2;
      goto LAB_0e0722ee;
    case 8:
      if ((byte)DAT_0e07229c[6] != 0) {
        *(undefined1 *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 7) = DAT_0e07229c[7];
        FUN_0e07381c(8,0);
        FUN_0e06c02c();
        return;
      }
      break;
    case 0xb:
      if (DAT_0e07229c[6] != '\x01') {
        return;
      }
      *(undefined1 *)(DAT_0e0724b4 + 0x45) = DAT_0e07229c[7];
      goto LAB_0e0723d0;
    case 0xd:
      if ((byte)DAT_0e07229c[6] != 0) {
        uVar19 = (byte)DAT_0e07229c[6] - 1;
        iVar17 = uVar19 * 0xe9 + 6;
        FUN_0e088668(DAT_0e0722b8 + iVar17,DAT_0e0722b4 + iVar17);
        FUN_0e070ae8(uVar19 & 0xffff,uVar19 * 0x12 + DAT_0e0722d4);
        FUN_0e07381c(8,0);
        if ((byte)puVar18[6] < 4) {
          FUN_0e068e64(puVar18[6] - 1);
        }
        FUN_0e070ba8(3);
        return;
      }
      break;
    case 0xe:
      if (DAT_0e07229c[6] != '\0') {
        iVar17 = FUN_0e070ae8(DAT_0e07229c[6],DAT_0e0722d8,DAT_0e07229c[7]);
        if (iVar17 == 0) {
          *puVar18 = 0xa2;
        }
        iVar17 = FUN_0e06fff0();
        if (iVar17 != 1) {
          return;
        }
        goto LAB_0e072276;
      }
      break;
    case 0x15:
      uVar12 = DAT_0e07229c[3];
      puVar6 = DAT_0e0724bc;
      goto LAB_0e072144;
    case 0x19:
      if ((byte)DAT_0e07229c[6] != 0) {
        iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0722b8;
        uVar7 = 8;
        *(undefined1 *)(iVar17 + 0x14) = DAT_0e07229c[7];
        *(ushort *)(iVar17 + 0x15) = *(ushort *)(puVar18 + 8) << 8 | *(ushort *)(puVar18 + 8) >> 8;
LAB_0e072184:
        FUN_0e07381c(uVar7,0);
      }
      goto LAB_0e072188;
    case 0x1a:
      if ((byte)DAT_0e07229c[6] != 0) {
        iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac;
        *(undefined1 *)(iVar17 + 0x17) = DAT_0e07229c[7];
        *(undefined1 *)(iVar17 + 0x18) = puVar18[8];
        goto LAB_0e072110;
      }
      break;
    case 0x1b:
      if ((byte)DAT_0e07229c[6] != 0) {
        *(undefined1 *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 0x1b) = DAT_0e07229c[7];
        goto LAB_0e072110;
      }
      break;
    case 0x1c:
      if ((byte)DAT_0e07229c[6] != 0) {
        iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac;
        *(undefined1 *)(iVar17 + 0x19) = DAT_0e07229c[7];
        *(undefined1 *)(iVar17 + 0x1a) = puVar18[8];
        goto LAB_0e072110;
      }
      break;
    case 0x1d:
      uVar12 = DAT_0e07229c[3];
      puVar6 = DAT_0e0724c0;
LAB_0e072144:
      FUN_0e088668(puVar6,puVar8,uVar12);
LAB_0e0723d0:
      uVar7 = 4;
LAB_0e072114:
      FUN_0e07381c(uVar7,0);
      return;
    }
    goto switchD_0e07201e_caseD_1;
  }
  if (0x1d < (bVar13 ^ 0x80)) goto switchD_0e07201e_caseD_1;
  switch(bVar13) {
  case 0x80:
    bVar13 = *DAT_0e0722a4;
    goto LAB_0e072138;
  case 0x81:
    *(undefined2 *)(DAT_0e07229c + 6) = 0;
    *(undefined4 *)(puVar18 + 8) = DAT_0e0722a0;
    cVar14 = '\x06';
    goto LAB_0e0720bc;
  case 0x82:
    puVar9 = DAT_0e0722c4 + 5;
    puVar8 = DAT_0e0722c0;
    puVar6 = DAT_0e0722c4;
    do {
      puVar16 = puVar6 + 1;
      puVar11 = puVar8 + 1;
      *puVar8 = *puVar6;
      puVar8 = puVar11;
      puVar6 = puVar16;
    } while (puVar16 != puVar9);
    *(undefined2 *)puVar11 = *(undefined2 *)puVar16;
    cVar14 = '\x16';
    goto LAB_0e0720bc;
  case 0x83:
    iVar17 = FUN_0e069ac4();
    if ((iVar17 != 0) && (bVar13 = *DAT_0e0722c8, bVar13 < 0x65)) {
      puVar18[6] = *DAT_0e0722cc;
LAB_0e0721c2:
      puVar18[7] = bVar13;
      cVar14 = '\x02';
      goto LAB_0e0720bc;
    }
    break;
  case 0x85:
    bVar13 = *(char *)(DAT_0e0722b8 + 4) + 1;
    goto LAB_0e072138;
  case 0x86:
    bVar13 = *(byte *)(DAT_0e0724ac + 5);
LAB_0e072138:
    DAT_0e07229c[6] = bVar13;
    cVar14 = '\x01';
    goto LAB_0e0720bc;
  case 0x87:
    if ((byte)DAT_0e07229c[6] == 0) goto LAB_0e0722ec;
    uVar15 = *(ushort *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 0x10);
    DAT_0e07229c[7] = (char)(uVar15 >> 8);
LAB_0e072350:
    puVar18[8] = (char)uVar15;
    cVar14 = '\x03';
    goto LAB_0e0720bc;
  case 0x88:
    if ((byte)DAT_0e07229c[6] != 0) {
      bVar13 = *(byte *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 7);
      goto LAB_0e0721c2;
    }
    break;
  case 0x8a:
    DAT_0e07229c[6] = (char)*(undefined4 *)(DAT_0e0724b0 + 0x10);
    puVar18[7] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 8);
    puVar18[8] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 0x10);
    puVar18[9] = (char)((uint)*(undefined4 *)(iVar5 + 0x10) >> 0x18);
    if (*(char *)(DAT_0e0724b4 + 0x45) == '\0') {
      uVar7 = 4;
      *(undefined1 *)(DAT_0e0724b4 + 0x45) = 1;
      goto LAB_0e072184;
    }
    goto LAB_0e072188;
  case 0x8e:
    if (DAT_0e07229c[6] != '\0') {
      iVar17 = FUN_0e070b48(DAT_0e07229c[6],DAT_0e0722b0 + 1);
      if (iVar17 == 0) {
        *puVar18 = 0xa2;
      }
      cVar14 = puVar18[7] + '\x02';
      goto LAB_0e0720bc;
    }
    break;
  case 0x95:
    FUN_0e088668(DAT_0e0724b8,DAT_0e0724bc,DAT_0e07229c[3]);
    cVar14 = '\b';
    goto LAB_0e0720bc;
  case 0x99:
    iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0722b8;
    DAT_0e07229c[7] = *(undefined1 *)(iVar17 + 0x14);
    uVar1 = *(undefined2 *)(iVar17 + 0x15);
    puVar18[8] = (char)((ushort)uVar1 >> 8);
    puVar18[9] = (char)uVar1;
LAB_0e072188:
    cVar14 = '\x04';
    goto LAB_0e0720bc;
  case 0x9a:
    if ((byte)DAT_0e07229c[6] != 0) {
      iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac;
      uVar15 = (ushort)*(byte *)(iVar17 + 0x18);
      DAT_0e07229c[7] = *(undefined1 *)(iVar17 + 0x17);
      goto LAB_0e072350;
    }
    break;
  case 0x9b:
    if ((byte)DAT_0e07229c[6] != 0) {
      bVar13 = *(byte *)(((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac + 0x1b);
      goto LAB_0e0721c2;
    }
    break;
  case 0x9c:
    if ((byte)DAT_0e07229c[6] != 0) {
      iVar17 = ((byte)DAT_0e07229c[6] - 1) * 0xe9 + DAT_0e0724ac;
      uVar15 = (ushort)*(byte *)(iVar17 + 0x1a);
      DAT_0e07229c[7] = *(undefined1 *)(iVar17 + 0x19);
      goto LAB_0e072350;
    }
    break;
  case 0x9d:
    puVar9 = DAT_0e0724c0 + 8;
    puVar8 = DAT_0e0724b8;
    puVar6 = DAT_0e0724c0;
    do {
      uVar7 = *puVar6;
      uVar10 = puVar6[1];
      puVar6 = puVar6 + 2;
      *puVar8 = uVar7;
      puVar8[1] = uVar10;
      puVar8 = puVar8 + 2;
    } while (puVar6 != puVar9);
    cVar14 = ' ';
LAB_0e0720bc:
    puVar18[3] = cVar14;
    return;
  }
switchD_0e07201e_caseD_1:
  uVar12 = 0xa3;
LAB_0e0722ee:
  *puVar18 = uVar12;
  return;
}

