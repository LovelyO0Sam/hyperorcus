
void FUN_0e06c9e8(void)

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
  
  iVar11 = FUN_0e06d1a0();
  pcVar3 = DAT_0e06cc94;
  pcVar2 = DAT_0e06cc90;
  if (iVar11 == 0) {
    return;
  }
  cVar22 = '\0';
  do {
    iVar11 = DAT_0e06cc98;
    cVar1 = *pcVar2;
    if (cVar1 != '\0') {
      FUN_0e06c814();
      FUN_0e06c89c((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x1d,0,0,0,in_r3);
      FUN_0e06c978();
      if ((*pcVar3 != '\0') &&
         ((*(char *)((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x1d) == '\0' ||
          (uVar18 = *DAT_0e06cc9c, *DAT_0e06cc9c = uVar18 + 1, 2999 < (ushort)(uVar18 + 1))))) {
        *pcVar3 = '\0';
      }
      pcVar8 = DAT_0e06ccf0;
      pbVar6 = DAT_0e06ccbc;
      pbVar12 = DAT_0e06ccb8;
      puVar5 = DAT_0e06ccb4;
      pcVar4 = DAT_0e06ccb0;
      puVar19 = DAT_0e06cca8;
      iVar24 = DAT_0e06cca4;
      if (*DAT_0e06cca0 == '\0') {
        if (*DAT_0e06ccb0 == '\0') {
          if (*DAT_0e06ccd0 == '\0') {
            if (*DAT_0e06cce8 != '\0') {
              uVar18 = *DAT_0e06ccec + 1;
              if (*DAT_0e06ccf0 == '\0') {
                if (uVar18 < 0xfa) {
                  *DAT_0e06ccec = uVar18;
                }
                else {
                  *DAT_0e06ccec = 0;
                  bVar16 = *DAT_0e06ccf4;
                  if (bVar16 - 6 < 6) {
                    *DAT_0e06ccf4 = bVar16 + 1;
                  }
                  else {
                    if (0xb < bVar16) {
                      *DAT_0e06ccf4 = 0;
                    }
                    *pcVar8 = '\x01';
                  }
                }
                uVar25 = 0;
                uVar14 = 0;
              }
              else {
                if (uVar18 < 0xfa) {
                  *DAT_0e06ccec = uVar18;
                }
                else {
                  *DAT_0e06ccec = 0;
                  pbVar12 = DAT_0e06ccf4;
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
              puVar19 = DAT_0e06cca8;
              *DAT_0e06cca8 = uVar14;
              puVar19[1] = 0;
              puVar19[2] = uVar25;
            }
          }
          else if (*DAT_0e06ccd4 == '\0') {
            if (*pcVar3 == '\0') {
              *DAT_0e06cca8 = 0;
              puVar19[1] = 0xa5;
              puVar19[2] = 0xd1;
            }
          }
          else if (*pcVar3 == '\0') {
            bVar16 = *DAT_0e06ccbc;
            if (bVar16 == 0) {
              uVar14 = 0xd2;
              uVar25 = 0x54;
            }
            else {
              uVar14 = 0;
              uVar25 = 0;
            }
            *DAT_0e06cca8 = uVar14;
            puVar19[1] = 0;
            puVar19[2] = uVar25;
            if ((ushort)(*DAT_0e06ccd8 + 1) < 1000) {
              *DAT_0e06ccd8 = *DAT_0e06ccd8 + 1;
            }
            else {
              *DAT_0e06ccd8 = 0;
              *pbVar6 = bVar16 ^ 1;
            }
          }
          iVar24 = FUN_0e06fff0();
          pbVar12 = DAT_0e06cce0;
          puVar19 = DAT_0e06cca8;
          if ((iVar24 == 1) && (*DAT_0e06ccdc == '\x01')) {
            bVar16 = *DAT_0e06cce0;
            if (bVar16 == 0) {
              uVar25 = 0;
              uVar14 = 0;
            }
            else {
              uVar14 = 0xff;
              uVar25 = 0xa5;
            }
            *DAT_0e06cca8 = uVar14;
            puVar19[1] = uVar25;
            puVar13 = DAT_0e06cce4;
            puVar19[2] = 0;
            uVar20 = *puVar13 + 1;
            if (uVar20 < 0xa7) {
LAB_0e06cbac:
              *puVar13 = uVar20;
            }
            else {
LAB_0e06cc84:
              *puVar13 = 0;
              *pbVar12 = bVar16 ^ 1;
            }
          }
          else {
            iVar24 = FUN_0e06fff0();
            pbVar12 = DAT_0e06cce0;
            puVar19 = DAT_0e06cca8;
            if ((iVar24 == 1) && (*DAT_0e06ccdc == '\x02')) {
              if (*DAT_0e06ccf8 == '\0') {
                bVar16 = *DAT_0e06cce0;
                if (bVar16 == 0) {
                  uVar25 = 0;
                  uVar14 = 0;
                }
                else {
                  uVar14 = 0xff;
                  uVar25 = 0xa5;
                }
                *DAT_0e06cca8 = uVar14;
                puVar19[1] = uVar25;
                puVar13 = DAT_0e06cce4;
                puVar19[2] = 0;
                uVar20 = *puVar13 + 1;
                if (999 < uVar20) goto LAB_0e06cc84;
                goto LAB_0e06cbac;
              }
            }
            else {
              iVar24 = FUN_0e06fff0();
              if ((iVar24 == 1) && (*DAT_0e06cfa0 == '\x03')) {
                *DAT_0e06cfa4 = 0;
                *DAT_0e06cfa8 = 0;
              }
            }
          }
        }
        else {
          uVar18 = *DAT_0e06ccb4;
          *DAT_0e06ccb4 = uVar18 + 1;
          if (999 < (ushort)(uVar18 + 1)) {
            bVar16 = *pbVar12;
            *puVar5 = 0;
            *pbVar12 = bVar16 + 1;
          }
          puVar19 = DAT_0e06cca8;
          iVar24 = (uint)*(byte *)(iVar11 + 4) * 0xe9;
          iVar24 = (uint)*(byte *)(iVar11 + iVar24 + 0x40) * 3 + iVar24 + iVar11;
          *DAT_0e06cca8 = *(undefined1 *)(iVar24 + 0x60);
          uVar14 = *(undefined1 *)(iVar24 + 0x62);
          puVar19[1] = *(undefined1 *)(iVar24 + 0x61);
          puVar19[2] = uVar14;
          if (4 < *pbVar12) {
            *pcVar4 = '\0';
            pbVar6 = DAT_0e06ccbc;
            *pbVar12 = 0;
            *pbVar6 = 0;
            *puVar19 = 0;
            puVar19[1] = 0;
            puVar19[2] = 0;
          }
        }
        if (((*DAT_0e06ccc0 != '\0') ||
            (((iVar24 = FUN_0e06fff0(), iVar24 == 1 && (*DAT_0e06cfa0 != '\x01')) &&
             (iVar24 = thunk_FUN_23003f48(), iVar24 != 7)))) &&
           (puVar21 = DAT_0e06cfd8, iVar24 = DAT_0e06cfc8, puVar10 = DAT_0e06cfc4,
           puVar13 = DAT_0e06cfc0, puVar9 = DAT_0e06cfb8, puVar7 = DAT_0e06cccc,
           puVar19 = DAT_0e06cca8, *(char *)(DAT_0e06ccc4 + 9) == '\0')) {
          if (*(char *)(DAT_0e06ccc8 + 9) == '\0') {
            if (*(char *)((int)DAT_0e06cfc0 + 9) == '\0') {
              if (*(char *)((int)DAT_0e06cfc4 + 9) == '\0') {
                if (*(char *)(DAT_0e06cfc8 + 9) == '\0') {
                  if (*(char *)((int)DAT_0e06cfd8 + 9) == '\0') goto LAB_0e06cd36;
                  if (*(char *)((int)DAT_0e06cfd8 + 6) == '\x01') {
                    *DAT_0e06cfb8 = 0xff;
                    puVar9[1] = 0;
                  }
                  else {
                    if (*(char *)((int)DAT_0e06cfd8 + 6) != '\x02') {
                      bVar26 = *(char *)((int)DAT_0e06cfd8 + 6) == '\x03';
                      goto LAB_0e06cdf6;
                    }
                    *DAT_0e06cfb8 = 0;
                    puVar9[1] = 0xff;
                  }
                  puVar9[2] = 0;
                  goto LAB_0e06cf48;
                }
                if (*(char *)(DAT_0e06cfc8 + 6) == '\x01') {
                  DAT_0e06cfb8[1] = 0xa5;
                  uVar14 = 0xd1;
                  *puVar9 = 0;
LAB_0e06cebe:
                  puVar9[2] = uVar14;
                }
                else {
                  if (*(char *)(DAT_0e06cfc8 + 6) == '\x02') {
                    uVar14 = 0xff;
                    *DAT_0e06cfb8 = 0;
                    puVar9[1] = 0;
                    goto LAB_0e06cebe;
                  }
                  if (*(char *)(DAT_0e06cfc8 + 6) == '\x03') {
                    *DAT_0e06cfb8 = 0xff;
                    puVar9[1] = 0x7f;
                    uVar14 = 0x50;
                    goto LAB_0e06cebe;
                  }
                }
                pbVar12 = DAT_0e06cfd0;
                puVar5 = DAT_0e06cfcc;
                uVar18 = *DAT_0e06cfcc;
                bVar16 = *DAT_0e06cfd0;
                *DAT_0e06cfcc = uVar18 + 1;
                pbVar6 = DAT_0e06cfd4;
                if (499 < (ushort)(uVar18 + 1)) {
                  *pbVar12 = bVar16 ^ 1;
                  bVar16 = *pbVar6;
                  *puVar5 = 0;
                  *pbVar6 = bVar16 + 1;
                  if (3 < (byte)(bVar16 + 1)) {
                    *pbVar12 = 0;
                    *pbVar6 = 0;
                    *(undefined1 *)(iVar24 + 9) = 0;
                    goto LAB_0e06ce7e;
                  }
                }
                bVar16 = *pbVar12;
              }
              else {
                if (*(char *)((int)DAT_0e06cfc4 + 6) == '\x01') {
                  *DAT_0e06cfb8 = 0;
                  puVar9[1] = 0xa5;
                  uVar14 = 0xd1;
LAB_0e06ce22:
                  puVar9[2] = uVar14;
                }
                else {
                  if (*(char *)((int)DAT_0e06cfc4 + 6) == '\x02') {
                    *DAT_0e06cfb8 = 0;
                    puVar9[1] = 0;
                    uVar14 = 0xff;
                    goto LAB_0e06ce22;
                  }
                  if (*(char *)((int)DAT_0e06cfc4 + 6) != '\x03') {
                    if (*(char *)((int)DAT_0e06cfc4 + 6) == '\x04') {
                      *DAT_0e06cfb8 = 0;
                    }
                    else {
                      if (*(char *)((int)DAT_0e06cfc4 + 6) != '\x05') goto LAB_0e06ce4a;
                      *DAT_0e06cfb8 = 0xff;
                    }
                    puVar9[1] = 0xff;
                    uVar14 = 0;
                    goto LAB_0e06ce22;
                  }
                  *DAT_0e06cfb8 = 0xff;
                  puVar9[1] = 0x7f;
                  puVar9[2] = 0x50;
                }
LAB_0e06ce4a:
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
              if (bVar16 != 0) goto LAB_0e06cd36;
            }
            else {
              if (*(char *)((int)DAT_0e06cfc0 + 6) == '\x02') {
                *DAT_0e06cfb8 = 0xff;
                puVar9[2] = 0;
                puVar9[1] = 0xa5;
              }
              puVar19 = DAT_0e06cfb8;
              if (*(char *)((int)puVar13 + 6) == '\x03') {
                *DAT_0e06cfb8 = 0;
                puVar19[1] = 0xff;
                puVar19[2] = 0;
              }
              puVar19 = DAT_0e06cfb8;
              if (*(char *)((int)puVar13 + 6) == '\x04') {
                *DAT_0e06cfb8 = 0xd2;
                puVar19[1] = 0;
                puVar19[2] = 0x54;
              }
              puVar19 = DAT_0e06cfb8;
              if (*(char *)((int)puVar13 + 6) == '\x05') {
                *DAT_0e06cfb8 = 0;
                puVar19[1] = 0;
                puVar19[2] = 0xff;
              }
              bVar26 = *(char *)((int)puVar13 + 6) == '\x06';
              puVar21 = puVar13;
LAB_0e06cdf6:
              puVar19 = DAT_0e06cfb8;
              if (bVar26) {
                *DAT_0e06cfb8 = 0xff;
                puVar19[1] = 0xff;
                puVar19[2] = 0xff;
              }
LAB_0e06cf48:
              uVar20 = *puVar21;
              *puVar21 = uVar20 + 1;
              if (999 < uVar20 + 1) {
                *puVar21 = 0;
                *(short *)(puVar21 + 1) = (short)puVar21[1] + 1;
              }
              if ((ushort)puVar21[1] < 2) goto LAB_0e06cd36;
              *(undefined1 *)((int)puVar21 + 9) = 0;
              *(undefined2 *)(puVar21 + 1) = 0;
            }
LAB_0e06ce7e:
            puVar19 = DAT_0e06cfb8;
            uVar14 = 0;
            *DAT_0e06cfb8 = 0;
            puVar19[1] = 0;
          }
          else {
            *DAT_0e06cca8 = *DAT_0e06cccc;
            uVar14 = puVar7[2];
            puVar19[1] = puVar7[1];
          }
          puVar19[2] = uVar14;
        }
LAB_0e06cd36:
        pbVar12 = DAT_0e06cfb0;
        puVar5 = DAT_0e06cfac;
        bVar16 = *DAT_0e06cfb0;
        uVar18 = *DAT_0e06cfac + 1;
        if (499 < uVar18) {
          uVar18 = 0;
        }
        *DAT_0e06cfb0 = bVar16 + 1;
        *puVar5 = uVar18;
        pbVar6 = DAT_0e06cfb4;
        if (0x27 < (byte)(bVar16 + 1)) {
          *pbVar12 = 0;
          puVar19 = DAT_0e06cfb8;
          uVar20 = (uint)*pbVar6;
          if ((uVar20 < 2) || (cVar22 != '\0')) {
            iVar24 = uVar20 * 3;
            uVar20 = ((uint)(byte)DAT_0e06cfb8[iVar24] * 0x1e) / 100;
            iVar23 = DAT_0e06cfbc + iVar24;
            *(char *)(DAT_0e06cfbc + iVar24) = (char)uVar20;
            uVar14 = puVar19[iVar24 + 2];
            *(undefined1 *)(iVar23 + 1) = puVar19[iVar24 + 1];
            *(undefined1 *)(iVar23 + 2) = uVar14;
            FUN_0e06d124(uVar20);
            cVar22 = cVar1;
          }
          *pbVar6 = 0;
        }
      }
      else {
        *DAT_0e06cca8 = *(undefined1 *)(DAT_0e06cca4 + 5);
        uVar14 = *(undefined1 *)(iVar24 + 7);
        puVar19[1] = *(undefined1 *)(iVar24 + 6);
        puVar19[2] = uVar14;
      }
    }
    if (*(char *)((uint)*(byte *)(iVar11 + 4) * 0xe9 + iVar11 + 0x14) == '\0') {
      sVar17 = 0;
      psVar15 = DAT_0e06ccac;
LAB_0e06ca78:
      *psVar15 = sVar17;
    }
    else if (*DAT_0e06cfdc != '\0') {
      sVar17 = *DAT_0e06cfe0 + 1;
      psVar15 = DAT_0e06cfe0;
      goto LAB_0e06ca78;
    }
    FUN_0e07e2f8(0x20,0);
  } while( true );
}

