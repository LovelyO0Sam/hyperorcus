
void FUN_0e06c9b4(void)

{
  char cVar1;
  char *pcVar2;
  char *pcVar3;
  char *pcVar4;
  ushort *puVar5;
  byte *pbVar6;
  undefined1 *puVar7;
  char *pcVar8;
  undefined1 *puVar9;
  uint *puVar10;
  int iVar11;
  byte *pbVar12;
  uint *puVar13;
  undefined1 uVar14;
  short *psVar15;
  byte bVar16;
  short sVar17;
  ushort uVar18;
  undefined4 in_r3;
  undefined1 *puVar19;
  uint uVar20;
  uint *puVar21;
  char cVar22;
  int iVar23;
  int iVar24;
  undefined1 uVar25;
  bool bVar26;
  
  iVar11 = FUN_0e06d16c();
  pcVar3 = DAT_0e06cc60;
  pcVar2 = DAT_0e06cc5c;
  if (iVar11 == 0) {
    return;
  }
  cVar22 = '\0';
  do {
    iVar11 = DAT_0e06cc64;
    cVar1 = *pcVar2;
    if (cVar1 != '\0') {
      FUN_0e06c7e0();
      FUN_0e06c868((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x1d,0,0,0,in_r3);
      FUN_0e06c944();
      if ((*pcVar3 != '\0') &&
         ((*(char *)((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x1d) == '\0' ||
          (uVar18 = *DAT_0e06cc68, *DAT_0e06cc68 = uVar18 + 1, 2999 < (ushort)(uVar18 + 1))))) {
        *pcVar3 = '\0';
      }
      pcVar8 = DAT_0e06ccbc;
      pbVar6 = DAT_0e06cc88;
      pbVar12 = DAT_0e06cc84;
      puVar5 = DAT_0e06cc80;
      pcVar4 = DAT_0e06cc7c;
      puVar19 = DAT_0e06cc74;
      iVar24 = DAT_0e06cc70;
      if (*DAT_0e06cc6c == '\0') {
        if (*DAT_0e06cc7c == '\0') {
          if (*DAT_0e06cc9c == '\0') {
            if (*DAT_0e06ccb4 != '\0') {
              uVar18 = *DAT_0e06ccb8 + 1;
              if (*DAT_0e06ccbc == '\0') {
                if (uVar18 < 0xfa) {
                  *DAT_0e06ccb8 = uVar18;
                }
                else {
                  *DAT_0e06ccb8 = 0;
                  bVar16 = *DAT_0e06ccc0;
                  if (bVar16 - 6 < 6) {
                    *DAT_0e06ccc0 = bVar16 + 1;
                  }
                  else {
                    if (0xb < bVar16) {
                      *DAT_0e06ccc0 = 0;
                    }
                    *pcVar8 = '\x01';
                  }
                }
                uVar25 = 0;
                uVar14 = 0;
              }
              else {
                if (uVar18 < 0xfa) {
                  *DAT_0e06ccb8 = uVar18;
                }
                else {
                  *DAT_0e06ccb8 = 0;
                  pbVar12 = DAT_0e06ccc0;
                  *pcVar8 = '\0';
                  bVar16 = *pbVar12 + 1;
                  if (bVar16 == 3) {
                    bVar16 = 6;
                  }
                  *pbVar12 = bVar16;
                }
                uVar25 = 0x41;
                uVar14 = 0xbb;
              }
              puVar19 = DAT_0e06cc74;
              *DAT_0e06cc74 = uVar14;
              puVar19[1] = 0;
              puVar19[2] = uVar25;
            }
          }
          else if (*DAT_0e06cca0 == '\0') {
            if (*pcVar3 == '\0') {
              *DAT_0e06cc74 = 0;
              puVar19[1] = 0xa5;
              puVar19[2] = 0xd1;
            }
          }
          else if (*pcVar3 == '\0') {
            bVar16 = *DAT_0e06cc88;
            if (bVar16 == 0) {
              uVar14 = 0xd2;
              uVar25 = 0x54;
            }
            else {
              uVar14 = 0;
              uVar25 = 0;
            }
            *DAT_0e06cc74 = uVar14;
            puVar19[1] = 0;
            puVar19[2] = uVar25;
            if ((ushort)(*DAT_0e06cca4 + 1) < 1000) {
              *DAT_0e06cca4 = *DAT_0e06cca4 + 1;
            }
            else {
              *DAT_0e06cca4 = 0;
              *pbVar6 = bVar16 ^ 1;
            }
          }
          iVar24 = FUN_0e06ffc8();
          pbVar12 = DAT_0e06ccac;
          puVar19 = DAT_0e06cc74;
          if ((iVar24 == 1) && (*DAT_0e06cca8 == '\x01')) {
            bVar16 = *DAT_0e06ccac;
            if (bVar16 == 0) {
              uVar25 = 0;
              uVar14 = 0;
            }
            else {
              uVar14 = 0xff;
              uVar25 = 0xa5;
            }
            *DAT_0e06cc74 = uVar14;
            puVar19[1] = uVar25;
            puVar13 = DAT_0e06ccb0;
            puVar19[2] = 0;
            uVar20 = *puVar13 + 1;
            if (uVar20 < 0xa7) {
LAB_0e06cb78:
              *puVar13 = uVar20;
            }
            else {
LAB_0e06cc50:
              *puVar13 = 0;
              *pbVar12 = bVar16 ^ 1;
            }
          }
          else {
            iVar24 = FUN_0e06ffc8();
            pbVar12 = DAT_0e06ccac;
            puVar19 = DAT_0e06cc74;
            if ((iVar24 == 1) && (*DAT_0e06cca8 == '\x02')) {
              if (*DAT_0e06ccc4 == '\0') {
                bVar16 = *DAT_0e06ccac;
                if (bVar16 == 0) {
                  uVar25 = 0;
                  uVar14 = 0;
                }
                else {
                  uVar14 = 0xff;
                  uVar25 = 0xa5;
                }
                *DAT_0e06cc74 = uVar14;
                puVar19[1] = uVar25;
                puVar13 = DAT_0e06ccb0;
                puVar19[2] = 0;
                uVar20 = *puVar13 + 1;
                if (999 < uVar20) goto LAB_0e06cc50;
                goto LAB_0e06cb78;
              }
            }
            else {
              iVar24 = FUN_0e06ffc8();
              if ((iVar24 == 1) && (*DAT_0e06cf6c == '\x03')) {
                *DAT_0e06cf70 = 0;
                *DAT_0e06cf74 = 0;
              }
            }
          }
        }
        else {
          uVar18 = *DAT_0e06cc80;
          *DAT_0e06cc80 = uVar18 + 1;
          if (999 < (ushort)(uVar18 + 1)) {
            bVar16 = *pbVar12;
            *puVar5 = 0;
            *pbVar12 = bVar16 + 1;
          }
          puVar19 = DAT_0e06cc74;
          iVar24 = (uint)*(byte *)(iVar11 + 4) * 0xe9;
          iVar24 = (uint)*(byte *)(iVar11 + iVar24 + 0x40) * 3 + iVar24 + iVar11;
          *DAT_0e06cc74 = *(undefined1 *)(iVar24 + 0x60);
          uVar14 = *(undefined1 *)(iVar24 + 0x62);
          puVar19[1] = *(undefined1 *)(iVar24 + 0x61);
          puVar19[2] = uVar14;
          if (4 < *pbVar12) {
            *pcVar4 = '\0';
            pbVar6 = DAT_0e06cc88;
            *pbVar12 = 0;
            *pbVar6 = 0;
            *puVar19 = 0;
            puVar19[1] = 0;
            puVar19[2] = 0;
          }
        }
        if (((*DAT_0e06cc8c != '\0') ||
            (((iVar24 = FUN_0e06ffc8(), iVar24 == 1 && (*DAT_0e06cf6c != '\x01')) &&
             (iVar24 = thunk_FUN_23003f48(), iVar24 != 7)))) &&
           (puVar21 = DAT_0e06cfa4, iVar24 = DAT_0e06cf94, puVar10 = DAT_0e06cf90,
           puVar13 = DAT_0e06cf8c, puVar9 = DAT_0e06cf84, puVar7 = DAT_0e06cc98,
           puVar19 = DAT_0e06cc74, *(char *)(DAT_0e06cc90 + 9) == '\0')) {
          if (*(char *)(DAT_0e06cc94 + 9) == '\0') {
            if (*(char *)((int)DAT_0e06cf8c + 9) == '\0') {
              if (*(char *)((int)DAT_0e06cf90 + 9) == '\0') {
                if (*(char *)(DAT_0e06cf94 + 9) == '\0') {
                  if (*(char *)((int)DAT_0e06cfa4 + 9) == '\0') goto LAB_0e06cd02;
                  if (*(char *)((int)DAT_0e06cfa4 + 6) == '\x01') {
                    *DAT_0e06cf84 = 0xff;
                    puVar9[1] = 0;
                  }
                  else {
                    if (*(char *)((int)DAT_0e06cfa4 + 6) != '\x02') {
                      bVar26 = *(char *)((int)DAT_0e06cfa4 + 6) == '\x03';
                      goto LAB_0e06cdc2;
                    }
                    *DAT_0e06cf84 = 0;
                    puVar9[1] = 0xff;
                  }
                  puVar9[2] = 0;
                  goto LAB_0e06cf14;
                }
                if (*(char *)(DAT_0e06cf94 + 6) == '\x01') {
                  DAT_0e06cf84[1] = 0xa5;
                  uVar14 = 0xd1;
                  *puVar9 = 0;
LAB_0e06ce8a:
                  puVar9[2] = uVar14;
                }
                else {
                  if (*(char *)(DAT_0e06cf94 + 6) == '\x02') {
                    uVar14 = 0xff;
                    *DAT_0e06cf84 = 0;
                    puVar9[1] = 0;
                    goto LAB_0e06ce8a;
                  }
                  if (*(char *)(DAT_0e06cf94 + 6) == '\x03') {
                    *DAT_0e06cf84 = 0xff;
                    puVar9[1] = 0x7f;
                    uVar14 = 0x50;
                    goto LAB_0e06ce8a;
                  }
                }
                pbVar12 = DAT_0e06cf9c;
                puVar5 = DAT_0e06cf98;
                uVar18 = *DAT_0e06cf98;
                bVar16 = *DAT_0e06cf9c;
                *DAT_0e06cf98 = uVar18 + 1;
                pbVar6 = DAT_0e06cfa0;
                if (499 < (ushort)(uVar18 + 1)) {
                  *pbVar12 = bVar16 ^ 1;
                  bVar16 = *pbVar6;
                  *puVar5 = 0;
                  *pbVar6 = bVar16 + 1;
                  if (3 < (byte)(bVar16 + 1)) {
                    *pbVar12 = 0;
                    *pbVar6 = 0;
                    *(undefined1 *)(iVar24 + 9) = 0;
                    goto LAB_0e06ce4a;
                  }
                }
                bVar16 = *pbVar12;
              }
              else {
                if (*(char *)((int)DAT_0e06cf90 + 6) == '\x01') {
                  *DAT_0e06cf84 = 0;
                  puVar9[1] = 0xa5;
                  uVar14 = 0xd1;
LAB_0e06cdee:
                  puVar9[2] = uVar14;
                }
                else {
                  if (*(char *)((int)DAT_0e06cf90 + 6) == '\x02') {
                    *DAT_0e06cf84 = 0;
                    puVar9[1] = 0;
                    uVar14 = 0xff;
                    goto LAB_0e06cdee;
                  }
                  if (*(char *)((int)DAT_0e06cf90 + 6) != '\x03') {
                    if (*(char *)((int)DAT_0e06cf90 + 6) == '\x04') {
                      *DAT_0e06cf84 = 0;
                    }
                    else {
                      if (*(char *)((int)DAT_0e06cf90 + 6) != '\x05') goto LAB_0e06ce16;
                      *DAT_0e06cf84 = 0xff;
                    }
                    puVar9[1] = 0xff;
                    uVar14 = 0;
                    goto LAB_0e06cdee;
                  }
                  *DAT_0e06cf84 = 0xff;
                  puVar9[1] = 0x7f;
                  puVar9[2] = 0x50;
                }
LAB_0e06ce16:
                uVar20 = *puVar10;
                *puVar10 = uVar20 + 1;
                if (0xf9 < uVar20 + 1) {
                  *puVar10 = 0;
                  *(byte *)((int)puVar10 + 7) = *(byte *)((int)puVar10 + 7) ^ 1;
                  uVar18 = (short)puVar10[1] + 1;
                  *(ushort *)(puVar10 + 1) = uVar18;
                  if (3 < uVar18) {
                    *(undefined1 *)((int)puVar10 + 7) = 0;
                    *(undefined2 *)(puVar10 + 1) = 0;
                    *(undefined1 *)((int)puVar10 + 9) = 0;
                  }
                }
                bVar16 = *(byte *)((int)puVar10 + 7);
              }
              if (bVar16 != 0) goto LAB_0e06cd02;
            }
            else {
              if (*(char *)((int)DAT_0e06cf8c + 6) == '\x02') {
                *DAT_0e06cf84 = 0xff;
                puVar9[2] = 0;
                puVar9[1] = 0xa5;
              }
              puVar19 = DAT_0e06cf84;
              if (*(char *)((int)puVar13 + 6) == '\x03') {
                *DAT_0e06cf84 = 0;
                puVar19[1] = 0xff;
                puVar19[2] = 0;
              }
              puVar19 = DAT_0e06cf84;
              if (*(char *)((int)puVar13 + 6) == '\x04') {
                *DAT_0e06cf84 = 0xd2;
                puVar19[1] = 0;
                puVar19[2] = 0x54;
              }
              puVar19 = DAT_0e06cf84;
              if (*(char *)((int)puVar13 + 6) == '\x05') {
                *DAT_0e06cf84 = 0;
                puVar19[1] = 0;
                puVar19[2] = 0xff;
              }
              bVar26 = *(char *)((int)puVar13 + 6) == '\x06';
              puVar21 = puVar13;
LAB_0e06cdc2:
              puVar19 = DAT_0e06cf84;
              if (bVar26) {
                *DAT_0e06cf84 = 0xff;
                puVar19[1] = 0xff;
                puVar19[2] = 0xff;
              }
LAB_0e06cf14:
              uVar20 = *puVar21;
              *puVar21 = uVar20 + 1;
              if (999 < uVar20 + 1) {
                *puVar21 = 0;
                *(short *)(puVar21 + 1) = (short)puVar21[1] + 1;
              }
              if ((ushort)puVar21[1] < 2) goto LAB_0e06cd02;
              *(undefined1 *)((int)puVar21 + 9) = 0;
              *(undefined2 *)(puVar21 + 1) = 0;
            }
LAB_0e06ce4a:
            puVar19 = DAT_0e06cf84;
            uVar14 = 0;
            *DAT_0e06cf84 = 0;
            puVar19[1] = 0;
          }
          else {
            *DAT_0e06cc74 = *DAT_0e06cc98;
            uVar14 = puVar7[2];
            puVar19[1] = puVar7[1];
          }
          puVar19[2] = uVar14;
        }
LAB_0e06cd02:
        pbVar12 = DAT_0e06cf7c;
        puVar5 = DAT_0e06cf78;
        bVar16 = *DAT_0e06cf7c;
        uVar18 = *DAT_0e06cf78 + 1;
        if (499 < uVar18) {
          uVar18 = 0;
        }
        *DAT_0e06cf7c = bVar16 + 1;
        *puVar5 = uVar18;
        pbVar6 = DAT_0e06cf80;
        if (0x27 < (byte)(bVar16 + 1)) {
          *pbVar12 = 0;
          puVar19 = DAT_0e06cf84;
          uVar20 = (uint)*pbVar6;
          if ((uVar20 < 2) || (cVar22 != '\0')) {
            iVar24 = uVar20 * 3;
            uVar20 = ((uint)(byte)DAT_0e06cf84[iVar24] * 0x1e) / 100;
            iVar23 = DAT_0e06cf88 + iVar24;
            *(char *)(DAT_0e06cf88 + iVar24) = (char)uVar20;
            uVar14 = puVar19[iVar24 + 2];
            *(undefined1 *)(iVar23 + 1) = puVar19[iVar24 + 1];
            *(undefined1 *)(iVar23 + 2) = uVar14;
            FUN_0e06d0f0(uVar20);
            cVar22 = cVar1;
          }
          *pbVar6 = 0;
        }
      }
      else {
        *DAT_0e06cc74 = *(undefined1 *)(DAT_0e06cc70 + 5);
        uVar14 = *(undefined1 *)(iVar24 + 7);
        puVar19[1] = *(undefined1 *)(iVar24 + 6);
        puVar19[2] = uVar14;
      }
    }
    if (*(char *)((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x14) == '\0') {
      sVar17 = 0;
      psVar15 = DAT_0e06cc78;
LAB_0e06ca44:
      *psVar15 = sVar17;
    }
    else if (*DAT_0e06cfa8 != '\0') {
      sVar17 = *DAT_0e06cfac + 1;
      psVar15 = DAT_0e06cfac;
      goto LAB_0e06ca44;
    }
    FUN_0e07e2c0(0x20,0);
  } while( true );
}

