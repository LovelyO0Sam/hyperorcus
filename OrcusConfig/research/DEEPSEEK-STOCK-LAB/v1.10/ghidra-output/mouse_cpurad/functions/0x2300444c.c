
void FUN_2300444c(void)

{
  short sVar1;
  ushort uVar2;
  char cVar3;
  int iVar4;
  int iVar5;
  byte *pbVar6;
  char *pcVar7;
  byte *pbVar8;
  char *pcVar9;
  undefined1 *puVar10;
  int iVar11;
  int iVar12;
  uint *extraout_r1;
  uint *puVar13;
  char *extraout_r1_00;
  char *extraout_r1_01;
  char *pcVar14;
  undefined1 uVar15;
  byte bVar16;
  undefined4 in_r3;
  uint uVar17;
  
  iVar12 = DAT_23004a00;
  iVar4 = DAT_230046fc;
  if (*(char *)(DAT_230046fc + 2) != '\0') {
    if (*(char *)(DAT_230046fc + 1) != '\0') {
      FUN_2300320c(*DAT_23004700);
    }
    pbVar6 = DAT_2300473c;
    cVar3 = *(char *)(iVar4 + 0x186);
    if (cVar3 != '\x06') {
      if (cVar3 == '\b') {
        *DAT_2300473c = *DAT_2300473c + 1;
        iVar12 = DAT_23004a00;
        pcVar7 = DAT_23004740;
        if (*(char *)(iVar4 + 1) == '\0') {
          *(undefined4 *)(DAT_23004a00 + 0x504) = 1;
          *(undefined4 *)(iVar12 + 0x504) = 4;
          *(undefined4 *)(iVar12 + 0x504) = 2;
          iVar5 = DAT_23004a10;
          *(undefined4 *)(iVar12 + 0x504) = 0x10;
          *(int *)(iVar12 + 0xaed0) = iVar5;
          FUN_23004440(iVar5 + -0x80);
          *(byte *)(iVar4 + 199) = *DAT_23004a18 | *DAT_23004a14 << 1;
          thunk_FUN_0e088668(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
          puVar10 = DAT_23004a1c;
          *(undefined1 *)(iVar4 + 0x186) = 4;
          *puVar10 = 0;
        }
        else {
          if (*DAT_23004740 == '\0') {
            if ((*DAT_23004744 == 1) || (*DAT_23004744 - 0x10 < 0x70)) {
              iVar12 = FUN_23004260(DAT_23004748,1);
              pcVar14 = DAT_2300474c;
              if ((iVar12 == 1) &&
                 ((*pcVar7 = '\x01', *pcVar14 != '\0' ||
                  ((((iVar12 = FUN_23004d88(), iVar12 != 0 ||
                     (iVar12 = FUN_23004d88(1), iVar12 != 0)) ||
                    (uVar17 = FUN_23004d88(2), 2 < uVar17)) && (*DAT_23004750 == '\x02')))))) {
LAB_230045b4:
                *DAT_23004754 = '\x01';
              }
            }
            else {
              iVar12 = FUN_23004260(DAT_23004748,0);
              if (iVar12 == 1) {
                *pcVar7 = '\x01';
                iVar12 = FUN_23004d88(0);
                if (((iVar12 == 0) || (iVar12 = FUN_23004d88(1), iVar12 == 0)) ||
                   (iVar12 = FUN_23004d88(2), iVar12 == 0)) goto LAB_230045b4;
              }
            }
          }
          pcVar14 = DAT_23004758;
          puVar13 = DAT_23004710;
          if ((*DAT_23004758 == '\x02') &&
             (*DAT_23004710 = *DAT_23004710 + 1, *DAT_2300471c <= *puVar13)) {
            *puVar13 = 0;
            uVar17 = (*(byte *)(DAT_23004720 + 2) + 1) % 5;
            *(char *)(DAT_23004720 + 2) = (char)uVar17;
            *(short *)(DAT_2300470c + 0xe) = *(short *)(DAT_2300470c + 0xe) + 1;
            FUN_23003338(*(undefined1 *)(DAT_23004724 + uVar17));
            pcVar14 = extraout_r1_00;
          }
          iVar11 = DAT_23004a10;
          iVar5 = DAT_23004a00;
          pcVar9 = DAT_23004760;
          iVar12 = DAT_23004708;
          if (((*pbVar6 < *DAT_2300475c) && (*DAT_23004754 == '\0')) && (*DAT_23004760 == '\0')) {
LAB_230047c6:
            puVar13 = DAT_230049ec;
            if ((*pcVar14 == '\x01') &&
               (*DAT_230049ec = *DAT_230049ec + 1, *DAT_230049f0 <= *puVar13)) {
              *puVar13 = 0;
              uVar17 = (*(byte *)(DAT_230049f4 + 2) + 1) % 5;
              *(char *)(DAT_230049f4 + 2) = (char)uVar17;
              *(short *)(DAT_230049f8 + 0xe) = *(short *)(DAT_230049f8 + 0xe) + 1;
              FUN_23003338(*(undefined1 *)(DAT_230049fc + uVar17));
              pcVar14 = extraout_r1_01;
            }
            iVar12 = DAT_23004a04;
            iVar4 = DAT_23004a00;
            if (*pcVar14 == '\x01') {
              *(undefined4 *)(DAT_23004a00 + 0x508) = 4;
              iVar12 = DAT_23004a04;
              *(undefined4 *)(iVar4 + 0x508) = 1;
              *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar4 + 0x508) = 8;
              iVar4 = DAT_23004a08;
              *(undefined4 *)(DAT_23004a08 + 0x150) = 0;
              *(undefined4 *)(iVar4 + 0x304) = 0x100000;
              uVar2 = *DAT_23004a0c;
              *(uint *)(iVar4 + 0x540) = uVar2 - 0x29;
              *(uint *)(iVar4 + 0x550) = uVar2 - 0x3f;
            }
            else if (*pcVar14 == '\x02') {
              *(uint *)(DAT_23004a04 + 0x400) = *(uint *)(DAT_23004a04 + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar12 + -0x9af8) = 8;
            }
          }
          else {
            cVar3 = *pcVar14;
            if (*pcVar7 == '\0') {
              if (*DAT_23004760 == '\0') {
                *pbVar6 = 0;
                goto LAB_230047c6;
              }
              *(undefined4 *)(DAT_23004a00 + 0x504) = 2;
              iVar12 = DAT_23004a04;
              *(undefined4 *)(iVar5 + 0x504) = 0x10;
              *(int *)(iVar12 + 0xed0) = iVar11;
              FUN_23004440(iVar11 + -0x80);
              *(byte *)(iVar4 + 199) =
                   *DAT_23004a18 | *DAT_23004a14 << 1 | (byte)(*DAT_230049ec << 2);
              thunk_FUN_0e088668(iVar11,iVar11 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              puVar10 = DAT_23004a1c;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *puVar10 = 0;
              *pcVar9 = '\0';
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar5 + 0x504) = 1;
                *(undefined4 *)(iVar5 + 0x504) = 4;
                *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar5 + 0x508) = 8;
                iVar4 = DAT_23004a08;
                *(undefined4 *)(DAT_23004a08 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              *pbVar6 = 0;
            }
            else {
              *(undefined4 *)(DAT_23004708 + 0x504) = 2;
              iVar5 = DAT_23004764;
              *(undefined4 *)(iVar12 + 0x504) = 0x10;
              pbVar8 = DAT_23004748;
              *(int *)(DAT_23004718 + 0xed0) = iVar5;
              thunk_FUN_0e088668(iVar5 + -0x80,pbVar8,*pbVar8 + 1);
              *DAT_23004728 = 0;
              *(byte *)(iVar4 + 199) =
                   *DAT_23004730 | *DAT_2300472c << 1 | (byte)(*DAT_23004710 << 2);
              thunk_FUN_0e088668(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              pcVar14 = DAT_23004750;
              *DAT_23004768 = 0;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *DAT_2300476c = *pcVar14;
              puVar10 = DAT_23004770;
              iVar4 = DAT_23004718;
              *DAT_23004774 = *DAT_23004770;
              *pcVar14 = '\0';
              *puVar10 = 0;
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar12 + 0x504) = 1;
                *(undefined4 *)(iVar12 + 0x504) = 4;
                *(uint *)(iVar4 + 0x400) = *(uint *)(iVar4 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar12 + 0x508) = 8;
                iVar4 = DAT_23004778;
                *(undefined4 *)(DAT_23004778 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              puVar10 = DAT_2300477c;
              *pcVar9 = '\0';
              *puVar10 = 0;
              puVar10 = DAT_23004780;
              *pcVar7 = '\0';
              *puVar10 = 1;
              puVar10 = DAT_23004784;
              *pbVar6 = 0;
              *puVar10 = 0;
              *DAT_2300474c = '\0';
              *DAT_23004754 = '\0';
            }
          }
        }
        uVar15 = 1;
        goto LAB_23004532;
      }
      if (cVar3 != '\x04') {
        return;
      }
    }
    if (*(char *)(iVar4 + 1) == '\0') {
      if (3 < (byte)(*DAT_23004704 + 1)) {
        *DAT_23004704 = 0;
        FUN_230033e4();
        return;
      }
      *DAT_23004704 = *DAT_23004704 + 1;
    }
    iVar5 = DAT_2300470c;
    iVar12 = DAT_23004708;
    *(undefined4 *)(DAT_23004708 + 0x504) = 2;
    *(undefined4 *)(iVar12 + 0x504) = 0x10;
    puVar13 = DAT_23004710;
    *(short *)(iVar5 + 10) = *(short *)(iVar5 + 10) + 1;
    iVar12 = DAT_23004714;
    *(short *)(DAT_23004714 + 2) = *(short *)(DAT_23004714 + 2) + 1;
    *(short *)(iVar12 + 4) = *(short *)(iVar12 + 4) + 1;
    *(undefined4 *)(DAT_23004718 + 0x710) = 0x1c;
    if (*(char *)(iVar4 + 1) != '\0') {
      *puVar13 = *puVar13 + 1;
      iVar12 = DAT_23004720;
      if (*DAT_2300471c <= *puVar13) {
        *puVar13 = 0;
        uVar17 = (*(byte *)(iVar12 + 2) + 1) % 5;
        sVar1 = *(short *)(iVar5 + 0xe);
        *(char *)(iVar12 + 2) = (char)uVar17;
        *(short *)(iVar5 + 0xe) = sVar1 + 1;
        FUN_23003338(*(undefined1 *)(DAT_23004724 + uVar17));
        puVar13 = extraout_r1;
      }
      *DAT_23004728 = 1;
    }
    uVar17 = (uint)*DAT_23004730 | (uint)*DAT_2300472c << 1 | *puVar13 << 2;
    *(char *)(iVar4 + 199) = (char)uVar17;
    thunk_FUN_0e088668(DAT_23004734 + 0x80,DAT_23004734,*(byte *)(iVar4 + 0xc6) + 1,uVar17 & 0xff,
                       in_r3);
    uVar15 = 0;
    *(undefined1 *)(iVar4 + 0x186) = 4;
LAB_23004532:
    *DAT_23004738 = uVar15;
    return;
  }
  if (*(char *)(DAT_230046fc + 4) == '\0') {
    return;
  }
  if ((*(char *)(DAT_230046fc + 0x186) != '\x03') && (*(char *)(DAT_230046fc + 0x186) != '\x01')) {
    return;
  }
  *(undefined4 *)(DAT_23004a00 + 0x504) = 0x10;
  *(undefined4 *)(iVar12 + 0xaed0) = DAT_23004a20;
  bVar16 = *DAT_23004a24 + 1;
  if (*(char *)(iVar4 + 5) == '\0') {
    if (1 < bVar16) {
      *DAT_23004a24 = 0;
      uVar17 = *DAT_23004a2c + 1 & 1;
      *DAT_23004a2c = (byte)uVar17;
      iVar12 = DAT_23004a38 + (uint)*DAT_23004a34 * 2;
      goto LAB_230049c6;
    }
  }
  else if (bVar16 != 0) {
    *DAT_23004a24 = 0;
    uVar17 = *DAT_23004a2c + 1 & 1;
    *DAT_23004a2c = (byte)uVar17;
    iVar12 = DAT_23004a30;
LAB_230049c6:
    FUN_23003338(*(undefined1 *)(iVar12 + uVar17));
    goto LAB_2300499e;
  }
  *DAT_23004a24 = bVar16;
LAB_2300499e:
  thunk_FUN_0e088668(DAT_23004a28 + 0x80,DAT_23004a28,*(byte *)(iVar4 + 6) + 1);
  *(undefined1 *)(iVar4 + 0x186) = 1;
  return;
}

