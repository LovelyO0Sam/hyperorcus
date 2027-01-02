
void FUN_0e070c98(void)

{
  byte *pbVar1;
  byte bVar2;
  undefined2 uVar3;
  char cVar4;
  undefined1 *puVar5;
  undefined2 *puVar6;
  char *pcVar7;
  int iVar8;
  int iVar9;
  char *pcVar10;
  undefined1 uVar11;
  undefined4 *puVar12;
  undefined4 *puVar13;
  int iVar14;
  uint uVar15;
  byte bVar16;
  uint uVar17;
  uint uVar18;
  code *pcVar19;
  char cVar20;
  undefined1 *puVar21;
  undefined4 *puVar22;
  int iVar23;
  undefined4 *puVar24;
  undefined4 *puVar25;
  int iVar26;
  undefined1 *puVar27;
  int iVar28;
  
  iVar9 = DAT_0e071a48;
  iVar8 = DAT_0e0718bc;
  iVar28 = DAT_0e0714d8;
  pcVar7 = DAT_0e071230;
  iVar26 = DAT_0e07121c;
  iVar23 = DAT_0e070f70;
  iVar14 = DAT_0e070f5c;
  puVar5 = DAT_0e070f58;
  puVar21 = DAT_0e070f50;
  bVar16 = DAT_0e070f50[5];
  if (bVar16 < 0x1b) {
    switch(bVar16) {
    case 0:
      if (((byte)DAT_0e070f50[6] != 0) && (DAT_0e070f50[7] != '\0')) {
        if (*DAT_0e070f54 == '\0') {
          iVar23 = FUN_0e06fff0();
          iVar14 = DAT_0e070f5c;
          if (iVar23 != 1) goto LAB_0e070d86;
          *(undefined1 *)(((byte)puVar21[6] - 1) * 0xe9 + DAT_0e070f5c + 0x55) = puVar21[7];
          iVar23 = 0;
          puVar27 = puVar5;
          do {
            uVar11 = FUN_0e06ffd0(*(undefined1 *)(iVar14 + 0x55));
            iVar23 = iVar23 + 1;
            *puVar27 = uVar11;
            iVar14 = iVar14 + 0xe9;
            puVar27 = puVar27 + 1;
          } while (iVar23 != 3);
        }
        else {
          iVar23 = 0;
          *(undefined1 *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e070f5c + 0x55) =
               DAT_0e070f50[7];
          puVar27 = puVar5;
          do {
            uVar11 = FUN_0e06ffd0(*(undefined1 *)(iVar14 + 0x55));
            iVar23 = iVar23 + 1;
            *puVar27 = uVar11;
            iVar14 = iVar14 + 0xe9;
            puVar27 = puVar27 + 1;
          } while (iVar23 != 3);
        }
        FUN_0e07381c(8,0);
        FUN_0e06ffb8(5);
        puVar21[3] = 2;
LAB_0e070d86:
        puVar22 = DAT_0e070f60;
        *(undefined1 *)((int)DAT_0e070f60 + 9) = 1;
        *puVar22 = 0;
        *(undefined2 *)(puVar22 + 1) = 0;
        *(undefined1 *)((int)puVar22 + 7) = 1;
        *(undefined1 *)((int)puVar22 + 6) = puVar5[(byte)puVar21[6] - 1];
        return;
      }
      break;
    case 1:
      if ((byte)DAT_0e070f50[6] != 0) {
        bVar16 = DAT_0e070f50[7];
        uVar18 = (uint)bVar16;
        uVar17 = 0;
        if (4 < uVar18) {
          bVar16 = 5;
        }
        uVar15 = (byte)DAT_0e070f50[6] - 1;
        iVar23 = uVar15 * 0xe9;
        *(byte *)(DAT_0e070f5c + iVar23 + 0x3f) = bVar16;
        puVar21 = DAT_0e070f50;
        for (; puVar22 = DAT_0e070f64, (uVar17 & 0xff) < uVar18; uVar17 = uVar17 + 1) {
          iVar26 = iVar23 + (uVar17 + 0xe) * 4 + iVar14;
          uVar11 = puVar21[10];
          *(ushort *)(iVar26 + 9) = CONCAT11(puVar21[8],puVar21[9]);
          *(ushort *)(iVar26 + 0xb) = CONCAT11(uVar11,puVar21[0xb]);
          puVar21 = puVar21 + 4;
        }
        uVar17 = (uint)*(byte *)(iVar14 + 4);
        if (uVar15 != uVar17) {
          return;
        }
        iVar23 = uVar17 * 0xe9 + iVar14;
        puVar12 = DAT_0e070f64;
        puVar24 = (undefined4 *)(iVar23 + 0x3f);
        do {
          puVar25 = puVar24 + 1;
          puVar13 = puVar12 + 1;
          *puVar12 = *puVar24;
          puVar12 = puVar13;
          puVar24 = puVar25;
        } while (puVar25 != (undefined4 *)(iVar23 + 0x5f));
        *(undefined1 *)puVar13 = *(undefined1 *)puVar25;
        puVar6 = DAT_0e070f68;
        bVar16 = *(byte *)((int)puVar22 + 1);
        iVar23 = uVar17 * 0xe9 + iVar14;
        uVar3 = *(undefined2 *)((int)puVar22 + (uint)bVar16 * 4 + 2);
        *(undefined2 *)(iVar23 + 0x37) = uVar3;
        *puVar6 = uVar3;
        uVar3 = *(undefined2 *)(puVar22 + bVar16 + 1);
        *(undefined1 *)(iVar23 + 0x5e) = 0;
        *(undefined2 *)(iVar23 + 0x39) = uVar3;
        puVar6[1] = uVar3;
        FUN_0e068c18();
        iVar14 = (uint)*(byte *)(iVar14 + 4) * 0xe9 + iVar14;
        if (*(char *)(iVar14 + 0x5e) != '\0') {
          *(undefined1 *)(iVar14 + 0x5e) = 0;
        }
        FUN_0e07381c(8,0);
        puVar22 = DAT_0e070f6c;
LAB_0e070e86:
        *(undefined1 *)((int)puVar22 + 9) = 1;
        *puVar22 = 0;
        *(undefined2 *)(puVar22 + 1) = 0;
        *(undefined1 *)((int)puVar22 + 7) = 1;
        return;
      }
      break;
    case 2:
      if ((byte)DAT_0e070f50[6] != 0) {
        bVar16 = DAT_0e070f50[7];
        if (4 < bVar16) {
          bVar16 = 5;
        }
        uVar17 = (byte)DAT_0e070f50[6] - 1;
        iVar14 = uVar17 * 0xe9 + DAT_0e07121c;
        *(byte *)(iVar14 + 0x40) = bVar16 - 1;
        puVar22 = DAT_0e071220;
        bVar16 = *(byte *)(iVar26 + 4);
        if (uVar17 == bVar16) {
          puVar12 = DAT_0e071220;
          puVar24 = (undefined4 *)(iVar14 + 0x3f);
          do {
            puVar25 = puVar24 + 1;
            puVar13 = puVar12 + 1;
            *puVar12 = *puVar24;
            puVar12 = puVar13;
            puVar24 = puVar25;
          } while (puVar25 != (undefined4 *)(iVar14 + 0x5f));
          *(undefined1 *)puVar13 = *(undefined1 *)puVar25;
          puVar6 = DAT_0e071224;
          bVar2 = *(byte *)((int)puVar22 + 1);
          iVar14 = (uint)bVar16 * 0xe9 + iVar26;
          uVar3 = *(undefined2 *)((int)puVar22 + (uint)bVar2 * 4 + 2);
          *(undefined2 *)(iVar14 + 0x37) = uVar3;
          *puVar6 = uVar3;
          uVar3 = *(undefined2 *)(puVar22 + bVar2 + 1);
          *(undefined1 *)(iVar14 + 0x5e) = 0;
          *(undefined2 *)(iVar14 + 0x39) = uVar3;
          puVar6[1] = uVar3;
          FUN_0e068c18();
          iVar26 = (uint)*(byte *)(iVar26 + 4) * 0xe9 + iVar26;
          if (*(char *)(iVar26 + 0x5e) != '\0') {
            *(undefined1 *)(iVar26 + 0x5e) = 0;
          }
        }
        FUN_0e07381c(8,0);
        *DAT_0e071228 = 1;
        puVar22 = DAT_0e07122c;
        goto LAB_0e070e86;
      }
      break;
    default:
      goto switchD_0e070ca8_caseD_3;
    case 4:
      if ((byte)DAT_0e070f50[6] != 0) {
        uVar17 = (byte)DAT_0e070f50[6] - 1;
        iVar14 = uVar17 * 0xe9 + DAT_0e07121c;
        *(bool *)(iVar14 + 0x57) = DAT_0e070f50[7] != '\0';
        if (((uVar17 == *(byte *)(iVar26 + 4)) && (*(int *)(DAT_0e071230 + 4) != 0)) &&
           (pcVar19 = *(code **)(*(int *)(DAT_0e071230 + 4) + 0x1f), pcVar19 != (code *)0x0)) {
          (*pcVar19)(*(undefined1 *)(iVar14 + 0x57));
        }
LAB_0e07104e:
        FUN_0e07381c(8,0);
        return;
      }
      break;
    case 8:
      uVar17 = (uint)(byte)DAT_0e070f50[6];
      if (uVar17 != 0) {
        cVar20 = *DAT_0e071230;
        if (cVar20 == '\x01') {
          cVar20 = DAT_0e070f50[7];
          if ((cVar20 != '\x02') && (cVar20 != '\x01')) break;
          *(char *)((uVar17 - 1) * 0xe9 + DAT_0e07121c + 0x5b) = cVar20;
          if ((uVar17 - 1 == (uint)*(byte *)(DAT_0e07121c + 4)) &&
             ((*(int *)(pcVar7 + 4) != 0 &&
              (pcVar19 = *(code **)(*(int *)(pcVar7 + 4) + 0x1b), pcVar19 != (code *)0x0)))) {
            (*pcVar19)(*(undefined1 *)((uVar17 - 1) * 0xe9 + DAT_0e07121c + 0x5b));
          }
        }
        else if (cVar20 == '\x02') {
          uVar18 = (byte)DAT_0e070f50[7] & 0x7f;
          if ((1 < uVar18 - 1) && (uVar18 != 7)) break;
          *(undefined1 *)((uVar17 - 1) * 0xe9 + DAT_0e07121c + 0x5b) = DAT_0e070f50[7];
          if ((uVar17 - 1 == (uint)*(byte *)(iVar26 + 4)) &&
             ((*(int *)(pcVar7 + 4) != 0 &&
              (pcVar19 = *(code **)(*(int *)(pcVar7 + 4) + 0x1b), pcVar19 != (code *)0x0)))) {
            (*pcVar19)();
          }
          puVar22 = DAT_0e071234;
          uVar11 = 1;
          *(undefined1 *)((int)DAT_0e071234 + 9) = 1;
          *puVar22 = 0;
          *(undefined2 *)(puVar22 + 1) = 0;
          bVar16 = puVar21[6];
          *(undefined1 *)((int)puVar22 + 7) = 1;
          cVar20 = *(char *)((bVar16 - 1) * 0xe9 + iVar26 + 0x5b);
          if (cVar20 == '\x02') {
            *(undefined1 *)((int)puVar22 + 6) = 3;
          }
          else {
            if (cVar20 == '\x01') {
              uVar11 = 2;
            }
            *(undefined1 *)((int)puVar22 + 6) = uVar11;
          }
        }
        else if (cVar20 == '\x04') {
          bVar16 = DAT_0e070f50[7];
          if (((bVar16 & 0xf0) != 0x80) && (0x1f < bVar16)) break;
          *(byte *)((uVar17 - 1) * 0xe9 + DAT_0e07121c + 0x5b) = bVar16;
          if ((uVar17 - 1 == (uint)*(byte *)(iVar26 + 4)) &&
             ((*(int *)(pcVar7 + 4) != 0 &&
              (pcVar19 = *(code **)(*(int *)(pcVar7 + 4) + 0x1b), pcVar19 != (code *)0x0)))) {
            (*pcVar19)();
          }
          puVar22 = DAT_0e071234;
          *(undefined1 *)((int)DAT_0e071234 + 9) = 1;
          *puVar22 = 0;
          *(undefined2 *)(puVar22 + 1) = 0;
          bVar16 = puVar21[6];
          *(undefined1 *)((int)puVar22 + 7) = 1;
          cVar20 = *(char *)((bVar16 - 1) * 0xe9 + iVar26 + 0x5b);
          if (cVar20 == '\x17') {
            *(undefined1 *)((int)puVar22 + 6) = 3;
          }
          else if (cVar20 == '\x15') {
            *(undefined1 *)((int)puVar22 + 6) = 5;
          }
          else if (cVar20 == '\x13') {
            *(undefined1 *)((int)puVar22 + 6) = 4;
          }
          else if (cVar20 == '\x01') {
            *(undefined1 *)((int)puVar22 + 6) = 2;
          }
          else if (cVar20 == -0x79) {
            *(undefined1 *)((int)puVar22 + 6) = 1;
          }
        }
LAB_0e0710b6:
        FUN_0e07381c(8,0);
        goto LAB_0e071850;
      }
      break;
    case 9:
      if ((byte)DAT_0e070f50[6] != 0) {
        uVar17 = (byte)DAT_0e070f50[6] - 1;
        *(bool *)(uVar17 * 0xe9 + DAT_0e07121c + 0x56) = DAT_0e070f50[7] != '\0';
        if (((uVar17 == *(byte *)(iVar26 + 4)) && (*(int *)(DAT_0e071230 + 4) != 0)) &&
           (pcVar19 = *(code **)(*(int *)(DAT_0e071230 + 4) + 0x17), pcVar19 != (code *)0x0)) {
          (*pcVar19)();
        }
        goto LAB_0e0710b6;
      }
      break;
    case 10:
      if ((byte)DAT_0e070f50[6] != 0) {
        uVar17 = (byte)DAT_0e070f50[6] - 1;
        *(bool *)(uVar17 * 0xe9 + DAT_0e0714d8 + 0x58) = DAT_0e070f50[7] != '\0';
        if (((uVar17 == *(byte *)(iVar28 + 4)) && (*(int *)(DAT_0e0714dc + 4) != 0)) &&
           (pcVar19 = *(code **)(*(int *)(DAT_0e0714dc + 4) + 0x23), pcVar19 != (code *)0x0)) {
          (*pcVar19)();
        }
        goto LAB_0e0710b6;
      }
      break;
    case 0xb:
      if ((byte)DAT_0e070f50[6] != 0) {
        cVar20 = DAT_0e070f50[7];
        uVar17 = (byte)DAT_0e070f50[6] - 1;
        iVar14 = uVar17 * 0xe9 + DAT_0e0714d8;
        *(bool *)(iVar14 + 0x59) = cVar20 != '\0';
        puVar22 = DAT_0e0714e0;
        cVar4 = *(char *)(iVar14 + 0x5d);
        *(undefined1 *)((int)DAT_0e0714e0 + 9) = 1;
        if (cVar4 == '\0') {
          if (cVar20 != '\0') {
            *puVar22 = 0;
            *(undefined2 *)(puVar22 + 1) = 0;
            *(undefined1 *)((int)puVar22 + 7) = 1;
            *(undefined1 *)((int)puVar22 + 6) = 2;
            goto LAB_0e071326;
          }
          *puVar22 = 0;
          *(undefined2 *)(puVar22 + 1) = 0;
          *(undefined1 *)((int)puVar22 + 7) = 1;
          *(undefined1 *)((int)puVar22 + 6) = 1;
        }
        else {
          *puVar22 = 0;
          *(undefined2 *)(puVar22 + 1) = 0;
          *(undefined1 *)((int)puVar22 + 7) = 1;
          *(undefined1 *)((int)puVar22 + 6) = 3;
          if (cVar20 != '\0') {
LAB_0e071326:
            pcVar7 = DAT_0e0714dc;
            if (uVar17 == *(byte *)(iVar28 + 4)) {
              if (*DAT_0e0714dc == '\x04') {
                iVar14 = *(int *)(DAT_0e0714dc + 4);
                if (*(char *)(uVar17 * 0xe9 + iVar28 + 0x5d) == '\0') {
                  if ((iVar14 != 0) && (*(code **)(iVar14 + 0xf) != (code *)0x0)) {
                    (**(code **)(iVar14 + 0xf))();
                  }
                }
                else if (((iVar14 != 0) && (*(int *)(iVar14 + 0xf) != 0)) &&
                        ((iVar14 = (**(code **)(iVar14 + 7))(), iVar14 != 4 ||
                         ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                          (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))))) {
                  (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
                }
              }
              else if ((*DAT_0e0714dc == '\x02') &&
                      (iVar14 = *(int *)(DAT_0e0714dc + 4), iVar14 != 0)) {
                pcVar19 = *(code **)(iVar14 + 0xf);
                if (*(char *)(uVar17 * 0xe9 + iVar28 + 0x5d) == '\0') {
                  if (pcVar19 != (code *)0x0) {
                    (*pcVar19)(4);
                  }
                }
                else if ((pcVar19 != (code *)0x0) &&
                        (iVar14 = (**(code **)(iVar14 + 7))(), iVar14 != 5)) {
                  (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(5);
                }
              }
            }
            goto LAB_0e0710b6;
          }
        }
        pcVar7 = DAT_0e0714dc;
        iVar14 = uVar17 * 0xe9 + iVar28;
        bVar16 = *(byte *)(iVar14 + 0x55);
        if (bVar16 < 0x20) {
          if (uVar17 == *(byte *)(iVar28 + 4)) {
            if (*DAT_0e0714dc == '\x04') {
              iVar23 = *(int *)(DAT_0e0714dc + 4);
              if (*(char *)(iVar14 + 0x5d) == '\0') {
                if ((iVar23 != 0) && (*(code **)(iVar23 + 0xf) != (code *)0x0)) {
                  (**(code **)(iVar23 + 0xf))(2);
                }
              }
              else if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                      ((iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4 ||
                       ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                        (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))))) {
                (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
              }
            }
            else if (((*DAT_0e0714dc == '\x02') &&
                     (iVar23 = *(int *)(DAT_0e0714dc + 4), iVar23 != 0)) &&
                    (*(code **)(iVar23 + 0xf) != (code *)0x0)) {
              if (*(char *)(iVar14 + 0x5d) == '\0') {
                (**(code **)(iVar23 + 0xf))();
              }
              else {
                iVar14 = (**(code **)(iVar23 + 7))();
                if (iVar14 != 5) {
                  (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(5);
                }
              }
            }
          }
        }
        else if (uVar17 == *(byte *)(iVar28 + 4)) {
          cVar20 = *DAT_0e0714dc;
          if (cVar20 == '\x02') {
            iVar23 = *(int *)(DAT_0e0714dc + 4);
            if (iVar23 != 0) {
              pcVar19 = *(code **)(iVar23 + 0xf);
              if (*(char *)(iVar14 + 0x5d) == '\0') {
                if (pcVar19 != (code *)0x0) {
                  (*pcVar19)(4);
                }
              }
              else if ((pcVar19 != (code *)0x0) &&
                      (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 5)) {
                (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(5);
              }
            }
          }
          else if (bVar16 == 0x20) {
            if (cVar20 == '\x04') {
              iVar23 = *(int *)(DAT_0e0714dc + 4);
              if (*(char *)(iVar14 + 0x5d) == '\0') {
                if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                   (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 6)) {
                  (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(6);
                }
              }
              else if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                      ((iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4 ||
                       ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                        (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))))) {
                (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
              }
            }
          }
          else if (bVar16 == 0x40) {
            if (cVar20 == '\x04') {
              iVar23 = *(int *)(DAT_0e0714dc + 4);
              if (*(char *)(iVar14 + 0x5d) == '\0') {
                if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                   (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 7)) {
                  (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(7);
                }
              }
              else if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                      ((iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4 ||
                       ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                        (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))))) {
                (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
              }
            }
          }
          else if ((bVar16 == 0x80) && (cVar20 == '\x04')) {
            iVar23 = *(int *)(DAT_0e0714dc + 4);
            if (*(char *)(iVar14 + 0x5d) == '\0') {
              if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                 (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4)) {
                (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
              }
            }
            else if (((iVar23 != 0) && (*(int *)(iVar23 + 0xf) != 0)) &&
                    ((iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4 ||
                     ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                      (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))))) {
              (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
            }
          }
        }
        goto LAB_0e0710b6;
      }
      break;
    case 0xd:
      if ((byte)DAT_0e070f50[6] != 0) {
        *(bool *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e071a48 + 0x5a) =
             DAT_0e070f50[7] != '\0';
        goto LAB_0e0710b6;
      }
      break;
    case 0x13:
      uVar17 = (uint)(byte)DAT_0e070f50[6];
      if (uVar17 != 0) {
        cVar20 = DAT_0e070f50[7];
        if (cVar20 == '\x01') {
          if (*DAT_0e0718c0 == '\x01') goto switchD_0e070ca8_caseD_3;
          *(undefined1 *)((uVar17 - 1) * 0xe9 + DAT_0e0718bc + 0x5d) = 1;
        }
        else {
          uVar18 = uVar17 - 1;
          iVar14 = uVar18 * 0xe9 + DAT_0e0718bc;
          *(bool *)(iVar14 + 0x5d) = cVar20 != '\0';
          puVar22 = DAT_0e0718c4;
          if (cVar20 == '\0') {
            uVar11 = 1;
            cVar20 = *(char *)(iVar14 + 0x59);
            *(undefined1 *)((int)DAT_0e0718c4 + 9) = 1;
            if (cVar20 == '\0') {
              *puVar22 = 0;
              *(undefined2 *)(puVar22 + 1) = 0;
              *(undefined1 *)((int)puVar22 + 7) = 1;
            }
            else {
              *puVar22 = 0;
              *(undefined2 *)(puVar22 + 1) = 0;
              *(undefined1 *)((int)puVar22 + 7) = 1;
              uVar11 = 2;
            }
            *(undefined1 *)((int)puVar22 + 6) = uVar11;
            pcVar10 = DAT_0e071a4c;
            pcVar7 = DAT_0e0718c0;
            iVar14 = uVar18 * 0xe9 + iVar8;
            bVar16 = *(byte *)(iVar14 + 0x55);
            if (bVar16 == 0x80) {
              if ((((uVar18 == *(byte *)(iVar8 + 4)) &&
                   (iVar14 = *(int *)(DAT_0e0718c0 + 4), iVar14 != 0)) &&
                  (*(int *)(iVar14 + 7) != 0)) && (*(code **)(iVar14 + 0xf) != (code *)0x0)) {
                (**(code **)(iVar14 + 0xf))(4);
              }
            }
            else if (bVar16 == 0x40) {
              if (uVar18 == *(byte *)(iVar8 + 4)) {
                iVar14 = *(int *)(DAT_0e0718c0 + 4);
                if ((cVar20 == '\0') && (*DAT_0e0718c0 == '\x04')) {
                  if ((((iVar14 != 0) && (*(code **)(iVar14 + 7) != (code *)0x0)) &&
                      (iVar14 = (**(code **)(iVar14 + 7))(), iVar14 != 7)) &&
                     (pcVar19 = *(code **)(*(int *)(pcVar7 + 4) + 0xf), pcVar19 != (code *)0x0)) {
                    (*pcVar19)(7);
                  }
                }
                else if ((iVar14 != 0) &&
                        ((*(int *)(iVar14 + 7) != 0 && (*(code **)(iVar14 + 0xf) != (code *)0x0))))
                {
                  (**(code **)(iVar14 + 0xf))(4);
                }
              }
            }
            else if (bVar16 == 0x20) {
              if (uVar18 == *(byte *)(iVar8 + 4)) {
                iVar14 = *(int *)(DAT_0e0718c0 + 4);
                if ((cVar20 == '\0') && (*DAT_0e0718c0 == '\x04')) {
                  if ((((iVar14 != 0) && (*(code **)(iVar14 + 7) != (code *)0x0)) &&
                      (iVar14 = (**(code **)(iVar14 + 7))(), iVar14 != 6)) &&
                     (pcVar19 = *(code **)(*(int *)(pcVar7 + 4) + 0xf), pcVar19 != (code *)0x0)) {
                    (*pcVar19)(6);
                  }
                }
                else if ((iVar14 != 0) &&
                        ((*(int *)(iVar14 + 7) != 0 && (*(code **)(iVar14 + 0xf) != (code *)0x0))))
                {
                  (**(code **)(iVar14 + 0xf))(4);
                }
              }
            }
            else if ((bVar16 < 0x20) && (uVar18 == *(byte *)(iVar8 + 4))) {
              iVar23 = *(int *)(DAT_0e071a4c + 4);
              if ((*(char *)(iVar14 + 0x59) == '\0') || (*DAT_0e071a4c != '\x04')) {
                if ((((iVar23 != 0) && (*(code **)(iVar23 + 7) != (code *)0x0)) &&
                    (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 2)) &&
                   (pcVar19 = *(code **)(*(int *)(pcVar10 + 4) + 0xf), pcVar19 != (code *)0x0)) {
                  (*pcVar19)(2);
                }
              }
              else if ((((iVar23 != 0) && (*(code **)(iVar23 + 7) != (code *)0x0)) &&
                       (iVar14 = (**(code **)(iVar23 + 7))(), iVar14 != 4)) &&
                      (pcVar19 = *(code **)(*(int *)(pcVar10 + 4) + 0xf), pcVar19 != (code *)0x0)) {
                (*pcVar19)(4);
              }
            }
            goto LAB_0e0710b6;
          }
        }
        puVar22 = DAT_0e0718c4;
        *(undefined1 *)((int)DAT_0e0718c4 + 9) = 1;
        *puVar22 = 0;
        *(undefined2 *)(puVar22 + 1) = 0;
        *(undefined1 *)((int)puVar22 + 7) = 1;
        *(undefined1 *)((int)puVar22 + 6) = 3;
        pcVar7 = DAT_0e0718c0;
        if (((uint)*(byte *)(DAT_0e0718bc + 4) == uVar17 - 1) && (*(int *)(DAT_0e0718c0 + 4) != 0))
        {
          pcVar19 = *(code **)(*(int *)(DAT_0e0718c0 + 4) + 7);
          if (*DAT_0e0718c0 == '\x04') {
            if ((pcVar19 != (code *)0x0) &&
               (((iVar14 = (*pcVar19)(), iVar14 != 4 ||
                 ((*(code **)(*(int *)(pcVar7 + 4) + 0xb) != (code *)0x0 &&
                  (iVar14 = (**(code **)(*(int *)(pcVar7 + 4) + 0xb))(), iVar14 != 3)))) &&
                (*(code **)(*(int *)(pcVar7 + 4) + 0xf) != (code *)0x0)))) {
              (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(4);
            }
          }
          else if (((pcVar19 != (code *)0x0) && (iVar14 = (*pcVar19)(), iVar14 != 5)) &&
                  (*(code **)(*(int *)(pcVar7 + 4) + 0xf) != (code *)0x0)) {
            (**(code **)(*(int *)(pcVar7 + 4) + 0xf))(5);
          }
        }
        goto LAB_0e0710b6;
      }
      break;
    case 0x14:
      if ((byte)DAT_0e070f50[6] != 0) {
        *(undefined1 *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e071a48 + 0x5c) = DAT_0e070f50[7];
        FUN_0e07381c(8,0);
        if ((((byte)puVar21[6] - 1 == (uint)*(byte *)(iVar9 + 4)) &&
            (*(int *)(DAT_0e071a4c + 4) != 0)) &&
           (pcVar19 = *(code **)(*(int *)(DAT_0e071a4c + 4) + 0x27), pcVar19 != (code *)0x0)) {
          (*pcVar19)(*(undefined1 *)(((byte)puVar21[6] - 1) * 0xe9 + iVar9 + 0x5c));
        }
        goto LAB_0e071850;
      }
      break;
    case 0x15:
      cVar20 = DAT_0e070f50[8];
      if ((((((byte)DAT_0e070f50[6] - 1 & 0xff) < 3) && (-6 < (char)DAT_0e070f50[7])) &&
          ((char)DAT_0e070f50[7] < '\x06')) && ((-6 < cVar20 && (cVar20 < '\x06')))) {
        *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e0718bc + 0x5f) = cVar20;
        FUN_0e07381c(8,0);
LAB_0e071896:
        cVar20 = '\x03';
        goto LAB_0e070eee;
      }
      break;
    case 0x1a:
      if (((byte)DAT_0e070f50[3] < 3) || (DAT_0e070f50[6] != '\0')) {
        iVar14 = FUN_0e068ec0(DAT_0e071a44);
      }
      else {
        iVar14 = FUN_0e069104();
      }
      if (iVar14 != 0) {
        puVar21[3] = 0;
        if (puVar21[6] == '\0') {
          return;
        }
        goto LAB_0e07104e;
      }
    }
    goto LAB_0e070d3e;
  }
  if (0x1d < (bVar16 ^ 0x80)) goto switchD_0e070ca8_caseD_3;
  switch(bVar16) {
  case 0x80:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e070f5c + 0x55);
      goto LAB_0e070dea;
    }
    break;
  case 0x81:
    if ((byte)DAT_0e070f50[6] != 0) {
      bVar16 = 0;
      iVar26 = DAT_0e070f70 + 1;
      DAT_0e070f50[7] = *(undefined1 *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e070f5c + 0x3f);
      while( true ) {
        uVar17 = (uint)bVar16;
        if ((byte)puVar21[7] <= uVar17) break;
        iVar28 = uVar17 + 0xe;
        bVar16 = bVar16 + 1;
        *(char *)(iVar23 + uVar17 * 4) =
             (char)((ushort)*(undefined2 *)(((byte)puVar21[6] - 1) * 0xe9 + iVar28 * 4 + iVar14 + 9)
                   >> 8);
        *(char *)(iVar26 + uVar17 * 4) =
             (char)*(undefined2 *)(((byte)puVar21[6] - 1) * 0xe9 + iVar28 * 4 + iVar14 + 9);
        *(char *)(iVar23 + 2 + uVar17 * 4) =
             (char)((ushort)*(undefined2 *)
                             (((byte)puVar21[6] - 1) * 0xe9 + iVar28 * 4 + iVar14 + 0xb) >> 8);
        *(char *)(iVar23 + 3 + uVar17 * 4) =
             (char)*(undefined2 *)(((byte)puVar21[6] - 1) * 0xe9 + iVar28 * 4 + iVar14 + 0xb);
      }
      cVar20 = puVar21[7] * '\x04' + '\x02';
      goto LAB_0e070eee;
    }
    break;
  case 0x82:
    if ((byte)DAT_0e070f50[6] == 0) {
      return;
    }
    cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e07121c + 0x40) + '\x01';
LAB_0e070dea:
    DAT_0e070f50[7] = cVar20;
LAB_0e071850:
    cVar20 = '\x02';
LAB_0e070eee:
    puVar21[3] = cVar20;
    return;
  default:
    goto switchD_0e070ca8_caseD_3;
  case 0x84:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e07121c + 0x57);
      goto LAB_0e070dea;
    }
    break;
  case 0x88:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e07121c + 0x5b);
      goto LAB_0e070dea;
    }
    break;
  case 0x89:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e07121c + 0x56);
      goto LAB_0e070dea;
    }
    break;
  case 0x8a:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e0714d8 + 0x58);
      goto LAB_0e070dea;
    }
    break;
  case 0x8b:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e0718bc + 0x59);
      goto LAB_0e070dea;
    }
    break;
  case 0x8d:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e071a48 + 0x5a);
      goto LAB_0e070dea;
    }
    break;
  case 0x8f:
    if (*DAT_0e0718c0 != '\0') {
      DAT_0e070f50[6] = *DAT_0e0718c0;
      goto LAB_0e071850;
    }
    goto switchD_0e070ca8_caseD_3;
  case 0x93:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e0718bc + 0x5d);
      goto LAB_0e070dea;
    }
    break;
  case 0x94:
    if ((byte)DAT_0e070f50[6] != 0) {
      cVar20 = *(char *)(((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e071a48 + 0x5c);
      goto LAB_0e070dea;
    }
    break;
  case 0x95:
    pbVar1 = DAT_0e070f50 + 6;
    if ((*pbVar1 - 1 & 0xff) < 3) {
      DAT_0e070f50[7] = 0;
      puVar21[8] = *(undefined1 *)((*pbVar1 - 1) * 0xe9 + DAT_0e0718bc + 0x5f);
      goto LAB_0e071896;
    }
    break;
  case 0x97:
    if ((byte)DAT_0e070f50[6] != 0) {
      iVar14 = ((byte)DAT_0e070f50[6] - 1) * 0xe9 + DAT_0e071a48;
      uVar3 = *(undefined2 *)(iVar14 + 0x3b);
      DAT_0e070f50[7] = (char)((ushort)uVar3 >> 8);
      puVar21[8] = (char)uVar3;
      uVar3 = *(undefined2 *)(iVar14 + 0x3d);
      puVar21[0xb] = *(undefined1 *)(iVar14 + 0x5e);
      puVar21[9] = (char)((ushort)uVar3 >> 8);
      cVar20 = '\x06';
      puVar21[10] = (char)uVar3;
      goto LAB_0e070eee;
    }
    break;
  case 0x9a:
    iVar14 = FUN_0e068ffc(DAT_0e070f50[6],DAT_0e071a44,0x3a);
    if (iVar14 != 0) {
      cVar20 = '\"';
      goto LAB_0e070eee;
    }
    break;
  case 0x9c:
    uVar11 = FUN_0e06eccc(DAT_0e071a44);
    goto LAB_0e0718fc;
  case 0x9d:
    uVar11 = FUN_0e06edb0(DAT_0e070f50[6],DAT_0e071a44);
LAB_0e0718fc:
    puVar21[3] = uVar11;
    return;
  }
LAB_0e070d3e:
  uVar11 = 0xa2;
LAB_0e070d40:
  *puVar21 = uVar11;
  return;
switchD_0e070ca8_caseD_3:
  uVar11 = 0xa3;
  goto LAB_0e070d40;
}

