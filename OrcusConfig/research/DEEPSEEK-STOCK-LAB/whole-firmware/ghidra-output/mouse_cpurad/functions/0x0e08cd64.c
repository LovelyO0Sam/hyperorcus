
void FUN_0e08cd64(void)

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
  
  iVar12 = DAT_0e08d318;
  iVar4 = DAT_0e08d014;
  if (*(char *)(DAT_0e08d014 + 2) != '\0') {
    if (*(char *)(DAT_0e08d014 + 1) != '\0') {
      FUN_0e08bb24(*DAT_0e08d018);
    }
    pbVar6 = DAT_0e08d054;
    cVar3 = *(char *)(iVar4 + 0x186);
    if (cVar3 != '\x06') {
      if (cVar3 == '\b') {
        *DAT_0e08d054 = *DAT_0e08d054 + 1;
        iVar12 = DAT_0e08d318;
        pcVar7 = DAT_0e08d058;
        if (*(char *)(iVar4 + 1) == '\0') {
          *(undefined4 *)(DAT_0e08d318 + 0x504) = 1;
          *(undefined4 *)(iVar12 + 0x504) = 4;
          *(undefined4 *)(iVar12 + 0x504) = 2;
          iVar5 = DAT_0e08d328;
          *(undefined4 *)(iVar12 + 0x504) = 0x10;
          *(int *)(iVar12 + 0xaed0) = iVar5;
          FUN_0e08cd58(iVar5 + -0x80);
          *(byte *)(iVar4 + 199) = *DAT_0e08d330 | *DAT_0e08d32c << 1;
          thunk_FUN_0e0885fc(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
          puVar10 = DAT_0e08d334;
          *(undefined1 *)(iVar4 + 0x186) = 4;
          *puVar10 = 0;
        }
        else {
          if (*DAT_0e08d058 == '\0') {
            if ((*DAT_0e08d05c == 1) || (*DAT_0e08d05c - 0x10 < 0x70)) {
              iVar12 = FUN_0e08cb78(DAT_0e08d060,1);
              pcVar14 = DAT_0e08d064;
              if ((iVar12 == 1) &&
                 ((*pcVar7 = '\x01', *pcVar14 != '\0' ||
                  ((((iVar12 = FUN_0e08d6a0(), iVar12 != 0 ||
                     (iVar12 = FUN_0e08d6a0(1), iVar12 != 0)) ||
                    (uVar17 = FUN_0e08d6a0(2), 2 < uVar17)) && (*DAT_0e08d068 == '\x02')))))) {
LAB_0e08cecc:
                *DAT_0e08d06c = '\x01';
              }
            }
            else {
              iVar12 = FUN_0e08cb78(DAT_0e08d060,0);
              if (iVar12 == 1) {
                *pcVar7 = '\x01';
                iVar12 = FUN_0e08d6a0(0);
                if (((iVar12 == 0) || (iVar12 = FUN_0e08d6a0(1), iVar12 == 0)) ||
                   (iVar12 = FUN_0e08d6a0(2), iVar12 == 0)) goto LAB_0e08cecc;
              }
            }
          }
          pcVar14 = DAT_0e08d070;
          puVar13 = DAT_0e08d028;
          if ((*DAT_0e08d070 == '\x02') &&
             (*DAT_0e08d028 = *DAT_0e08d028 + 1, *DAT_0e08d034 <= *puVar13)) {
            *puVar13 = 0;
            uVar17 = (*(byte *)(DAT_0e08d038 + 2) + 1) % 5;
            *(char *)(DAT_0e08d038 + 2) = (char)uVar17;
            *(short *)(DAT_0e08d024 + 0xe) = *(short *)(DAT_0e08d024 + 0xe) + 1;
            FUN_0e08bc50(*(undefined1 *)(DAT_0e08d03c + uVar17));
            pcVar14 = extraout_r1_00;
          }
          iVar11 = DAT_0e08d328;
          iVar5 = DAT_0e08d318;
          pcVar9 = DAT_0e08d078;
          iVar12 = DAT_0e08d020;
          if (((*pbVar6 < *DAT_0e08d074) && (*DAT_0e08d06c == '\0')) && (*DAT_0e08d078 == '\0')) {
LAB_0e08d0de:
            puVar13 = DAT_0e08d304;
            if ((*pcVar14 == '\x01') &&
               (*DAT_0e08d304 = *DAT_0e08d304 + 1, *DAT_0e08d308 <= *puVar13)) {
              *puVar13 = 0;
              uVar17 = (*(byte *)(DAT_0e08d30c + 2) + 1) % 5;
              *(char *)(DAT_0e08d30c + 2) = (char)uVar17;
              *(short *)(DAT_0e08d310 + 0xe) = *(short *)(DAT_0e08d310 + 0xe) + 1;
              FUN_0e08bc50(*(undefined1 *)(DAT_0e08d314 + uVar17));
              pcVar14 = extraout_r1_01;
            }
            iVar12 = DAT_0e08d31c;
            iVar4 = DAT_0e08d318;
            if (*pcVar14 == '\x01') {
              *(undefined4 *)(DAT_0e08d318 + 0x508) = 4;
              iVar12 = DAT_0e08d31c;
              *(undefined4 *)(iVar4 + 0x508) = 1;
              *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar4 + 0x508) = 8;
              iVar4 = DAT_0e08d320;
              *(undefined4 *)(DAT_0e08d320 + 0x150) = 0;
              *(undefined4 *)(iVar4 + 0x304) = 0x100000;
              uVar2 = *DAT_0e08d324;
              *(uint *)(iVar4 + 0x540) = uVar2 - 0x29;
              *(uint *)(iVar4 + 0x550) = uVar2 - 0x3f;
            }
            else if (*pcVar14 == '\x02') {
              *(uint *)(DAT_0e08d31c + 0x400) = *(uint *)(DAT_0e08d31c + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar12 + -0x9af8) = 8;
            }
          }
          else {
            cVar3 = *pcVar14;
            if (*pcVar7 == '\0') {
              if (*DAT_0e08d078 == '\0') {
                *pbVar6 = 0;
                goto LAB_0e08d0de;
              }
              *(undefined4 *)(DAT_0e08d318 + 0x504) = 2;
              iVar12 = DAT_0e08d31c;
              *(undefined4 *)(iVar5 + 0x504) = 0x10;
              *(int *)(iVar12 + 0xed0) = iVar11;
              FUN_0e08cd58(iVar11 + -0x80);
              *(byte *)(iVar4 + 199) =
                   *DAT_0e08d330 | *DAT_0e08d32c << 1 | (byte)(*DAT_0e08d304 << 2);
              thunk_FUN_0e0885fc(iVar11,iVar11 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              puVar10 = DAT_0e08d334;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *puVar10 = 0;
              *pcVar9 = '\0';
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar5 + 0x504) = 1;
                *(undefined4 *)(iVar5 + 0x504) = 4;
                *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar5 + 0x508) = 8;
                iVar4 = DAT_0e08d320;
                *(undefined4 *)(DAT_0e08d320 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              *pbVar6 = 0;
            }
            else {
              *(undefined4 *)(DAT_0e08d020 + 0x504) = 2;
              iVar5 = DAT_0e08d07c;
              *(undefined4 *)(iVar12 + 0x504) = 0x10;
              pbVar8 = DAT_0e08d060;
              *(int *)(DAT_0e08d030 + 0xed0) = iVar5;
              thunk_FUN_0e0885fc(iVar5 + -0x80,pbVar8,*pbVar8 + 1);
              *DAT_0e08d040 = 0;
              *(byte *)(iVar4 + 199) =
                   *DAT_0e08d048 | *DAT_0e08d044 << 1 | (byte)(*DAT_0e08d028 << 2);
              thunk_FUN_0e0885fc(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              pcVar14 = DAT_0e08d068;
              *DAT_0e08d080 = 0;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *DAT_0e08d084 = *pcVar14;
              puVar10 = DAT_0e08d088;
              iVar4 = DAT_0e08d030;
              *DAT_0e08d08c = *DAT_0e08d088;
              *pcVar14 = '\0';
              *puVar10 = 0;
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar12 + 0x504) = 1;
                *(undefined4 *)(iVar12 + 0x504) = 4;
                *(uint *)(iVar4 + 0x400) = *(uint *)(iVar4 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar12 + 0x508) = 8;
                iVar4 = DAT_0e08d090;
                *(undefined4 *)(DAT_0e08d090 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              puVar10 = DAT_0e08d094;
              *pcVar9 = '\0';
              *puVar10 = 0;
              puVar10 = DAT_0e08d098;
              *pcVar7 = '\0';
              *puVar10 = 1;
              puVar10 = DAT_0e08d09c;
              *pbVar6 = 0;
              *puVar10 = 0;
              *DAT_0e08d064 = '\0';
              *DAT_0e08d06c = '\0';
            }
          }
        }
        uVar15 = 1;
        goto LAB_0e08ce4a;
      }
      if (cVar3 != '\x04') {
        return;
      }
    }
    if (*(char *)(iVar4 + 1) == '\0') {
      if (3 < (byte)(*DAT_0e08d01c + 1)) {
        *DAT_0e08d01c = 0;
        FUN_0e08bcfc();
        return;
      }
      *DAT_0e08d01c = *DAT_0e08d01c + 1;
    }
    iVar5 = DAT_0e08d024;
    iVar12 = DAT_0e08d020;
    *(undefined4 *)(DAT_0e08d020 + 0x504) = 2;
    *(undefined4 *)(iVar12 + 0x504) = 0x10;
    puVar13 = DAT_0e08d028;
    *(short *)(iVar5 + 10) = *(short *)(iVar5 + 10) + 1;
    iVar12 = DAT_0e08d02c;
    *(short *)(DAT_0e08d02c + 2) = *(short *)(DAT_0e08d02c + 2) + 1;
    *(short *)(iVar12 + 4) = *(short *)(iVar12 + 4) + 1;
    *(undefined4 *)(DAT_0e08d030 + 0x710) = 0x1c;
    if (*(char *)(iVar4 + 1) != '\0') {
      *puVar13 = *puVar13 + 1;
      iVar12 = DAT_0e08d038;
      if (*DAT_0e08d034 <= *puVar13) {
        *puVar13 = 0;
        uVar17 = (*(byte *)(iVar12 + 2) + 1) % 5;
        sVar1 = *(short *)(iVar5 + 0xe);
        *(char *)(iVar12 + 2) = (char)uVar17;
        *(short *)(iVar5 + 0xe) = sVar1 + 1;
        FUN_0e08bc50(*(undefined1 *)(DAT_0e08d03c + uVar17));
        puVar13 = extraout_r1;
      }
      *DAT_0e08d040 = 1;
    }
    uVar17 = (uint)*DAT_0e08d048 | (uint)*DAT_0e08d044 << 1 | *puVar13 << 2;
    *(char *)(iVar4 + 199) = (char)uVar17;
    thunk_FUN_0e0885fc(DAT_0e08d04c + 0x80,DAT_0e08d04c,*(byte *)(iVar4 + 0xc6) + 1,uVar17 & 0xff,
                       in_r3);
    uVar15 = 0;
    *(undefined1 *)(iVar4 + 0x186) = 4;
LAB_0e08ce4a:
    *DAT_0e08d050 = uVar15;
    return;
  }
  if (*(char *)(DAT_0e08d014 + 4) == '\0') {
    return;
  }
  if ((*(char *)(DAT_0e08d014 + 0x186) != '\x03') && (*(char *)(DAT_0e08d014 + 0x186) != '\x01')) {
    return;
  }
  *(undefined4 *)(DAT_0e08d318 + 0x504) = 0x10;
  *(undefined4 *)(iVar12 + 0xaed0) = DAT_0e08d338;
  bVar16 = *DAT_0e08d33c + 1;
  if (*(char *)(iVar4 + 5) == '\0') {
    if (1 < bVar16) {
      *DAT_0e08d33c = 0;
      uVar17 = *DAT_0e08d344 + 1 & 1;
      *DAT_0e08d344 = (byte)uVar17;
      iVar12 = DAT_0e08d350 + (uint)*DAT_0e08d34c * 2;
      goto LAB_0e08d2de;
    }
  }
  else if (bVar16 != 0) {
    *DAT_0e08d33c = 0;
    uVar17 = *DAT_0e08d344 + 1 & 1;
    *DAT_0e08d344 = (byte)uVar17;
    iVar12 = DAT_0e08d348;
LAB_0e08d2de:
    FUN_0e08bc50(*(undefined1 *)(iVar12 + uVar17));
    goto LAB_0e08d2b6;
  }
  *DAT_0e08d33c = bVar16;
LAB_0e08d2b6:
  thunk_FUN_0e0885fc(DAT_0e08d340 + 0x80,DAT_0e08d340,*(byte *)(iVar4 + 6) + 1);
  *(undefined1 *)(iVar4 + 0x186) = 1;
  return;
}

