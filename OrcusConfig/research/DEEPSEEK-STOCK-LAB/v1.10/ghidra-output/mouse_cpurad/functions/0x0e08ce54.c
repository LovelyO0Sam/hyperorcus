
void FUN_0e08ce54(void)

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
  
  iVar12 = DAT_0e08d408;
  iVar4 = DAT_0e08d104;
  if (*(char *)(DAT_0e08d104 + 2) != '\0') {
    if (*(char *)(DAT_0e08d104 + 1) != '\0') {
      FUN_0e08bc14(*DAT_0e08d108);
    }
    pbVar6 = DAT_0e08d144;
    cVar3 = *(char *)(iVar4 + 0x186);
    if (cVar3 != '\x06') {
      if (cVar3 == '\b') {
        *DAT_0e08d144 = *DAT_0e08d144 + 1;
        iVar12 = DAT_0e08d408;
        pcVar7 = DAT_0e08d148;
        if (*(char *)(iVar4 + 1) == '\0') {
          *(undefined4 *)(DAT_0e08d408 + 0x504) = 1;
          *(undefined4 *)(iVar12 + 0x504) = 4;
          *(undefined4 *)(iVar12 + 0x504) = 2;
          iVar5 = DAT_0e08d418;
          *(undefined4 *)(iVar12 + 0x504) = 0x10;
          *(int *)(iVar12 + 0xaed0) = iVar5;
          FUN_0e08ce48(iVar5 + -0x80);
          *(byte *)(iVar4 + 199) = *DAT_0e08d420 | *DAT_0e08d41c << 1;
          thunk_FUN_0e088668(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
          puVar10 = DAT_0e08d424;
          *(undefined1 *)(iVar4 + 0x186) = 4;
          *puVar10 = 0;
        }
        else {
          if (*DAT_0e08d148 == '\0') {
            if ((*DAT_0e08d14c == 1) || (*DAT_0e08d14c - 0x10 < 0x70)) {
              iVar12 = FUN_0e08cc68(DAT_0e08d150,1);
              pcVar14 = DAT_0e08d154;
              if ((iVar12 == 1) &&
                 ((*pcVar7 = '\x01', *pcVar14 != '\0' ||
                  ((((iVar12 = FUN_0e08d790(), iVar12 != 0 ||
                     (iVar12 = FUN_0e08d790(1), iVar12 != 0)) ||
                    (uVar17 = FUN_0e08d790(2), 2 < uVar17)) && (*DAT_0e08d158 == '\x02')))))) {
LAB_0e08cfbc:
                *DAT_0e08d15c = '\x01';
              }
            }
            else {
              iVar12 = FUN_0e08cc68(DAT_0e08d150,0);
              if (iVar12 == 1) {
                *pcVar7 = '\x01';
                iVar12 = FUN_0e08d790(0);
                if (((iVar12 == 0) || (iVar12 = FUN_0e08d790(1), iVar12 == 0)) ||
                   (iVar12 = FUN_0e08d790(2), iVar12 == 0)) goto LAB_0e08cfbc;
              }
            }
          }
          pcVar14 = DAT_0e08d160;
          puVar13 = DAT_0e08d118;
          if ((*DAT_0e08d160 == '\x02') &&
             (*DAT_0e08d118 = *DAT_0e08d118 + 1, *DAT_0e08d124 <= *puVar13)) {
            *puVar13 = 0;
            uVar17 = (*(byte *)(DAT_0e08d128 + 2) + 1) % 5;
            *(char *)(DAT_0e08d128 + 2) = (char)uVar17;
            *(short *)(DAT_0e08d114 + 0xe) = *(short *)(DAT_0e08d114 + 0xe) + 1;
            FUN_0e08bd40(*(undefined1 *)(DAT_0e08d12c + uVar17));
            pcVar14 = extraout_r1_00;
          }
          iVar11 = DAT_0e08d418;
          iVar5 = DAT_0e08d408;
          pcVar9 = DAT_0e08d168;
          iVar12 = DAT_0e08d110;
          if (((*pbVar6 < *DAT_0e08d164) && (*DAT_0e08d15c == '\0')) && (*DAT_0e08d168 == '\0')) {
LAB_0e08d1ce:
            puVar13 = DAT_0e08d3f4;
            if ((*pcVar14 == '\x01') &&
               (*DAT_0e08d3f4 = *DAT_0e08d3f4 + 1, *DAT_0e08d3f8 <= *puVar13)) {
              *puVar13 = 0;
              uVar17 = (*(byte *)(DAT_0e08d3fc + 2) + 1) % 5;
              *(char *)(DAT_0e08d3fc + 2) = (char)uVar17;
              *(short *)(DAT_0e08d400 + 0xe) = *(short *)(DAT_0e08d400 + 0xe) + 1;
              FUN_0e08bd40(*(undefined1 *)(DAT_0e08d404 + uVar17));
              pcVar14 = extraout_r1_01;
            }
            iVar12 = DAT_0e08d40c;
            iVar4 = DAT_0e08d408;
            if (*pcVar14 == '\x01') {
              *(undefined4 *)(DAT_0e08d408 + 0x508) = 4;
              iVar12 = DAT_0e08d40c;
              *(undefined4 *)(iVar4 + 0x508) = 1;
              *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar4 + 0x508) = 8;
              iVar4 = DAT_0e08d410;
              *(undefined4 *)(DAT_0e08d410 + 0x150) = 0;
              *(undefined4 *)(iVar4 + 0x304) = 0x100000;
              uVar2 = *DAT_0e08d414;
              *(uint *)(iVar4 + 0x540) = uVar2 - 0x29;
              *(uint *)(iVar4 + 0x550) = uVar2 - 0x3f;
            }
            else if (*pcVar14 == '\x02') {
              *(uint *)(DAT_0e08d40c + 0x400) = *(uint *)(DAT_0e08d40c + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar12 + 0x10) = 1;
              *(undefined4 *)(iVar12 + -0x9af8) = 8;
            }
          }
          else {
            cVar3 = *pcVar14;
            if (*pcVar7 == '\0') {
              if (*DAT_0e08d168 == '\0') {
                *pbVar6 = 0;
                goto LAB_0e08d1ce;
              }
              *(undefined4 *)(DAT_0e08d408 + 0x504) = 2;
              iVar12 = DAT_0e08d40c;
              *(undefined4 *)(iVar5 + 0x504) = 0x10;
              *(int *)(iVar12 + 0xed0) = iVar11;
              FUN_0e08ce48(iVar11 + -0x80);
              *(byte *)(iVar4 + 199) =
                   *DAT_0e08d420 | *DAT_0e08d41c << 1 | (byte)(*DAT_0e08d3f4 << 2);
              thunk_FUN_0e088668(iVar11,iVar11 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              puVar10 = DAT_0e08d424;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *puVar10 = 0;
              *pcVar9 = '\0';
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar5 + 0x504) = 1;
                *(undefined4 *)(iVar5 + 0x504) = 4;
                *(uint *)(iVar12 + 0x400) = *(uint *)(iVar12 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar5 + 0x508) = 8;
                iVar4 = DAT_0e08d410;
                *(undefined4 *)(DAT_0e08d410 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              *pbVar6 = 0;
            }
            else {
              *(undefined4 *)(DAT_0e08d110 + 0x504) = 2;
              iVar5 = DAT_0e08d16c;
              *(undefined4 *)(iVar12 + 0x504) = 0x10;
              pbVar8 = DAT_0e08d150;
              *(int *)(DAT_0e08d120 + 0xed0) = iVar5;
              thunk_FUN_0e088668(iVar5 + -0x80,pbVar8,*pbVar8 + 1);
              *DAT_0e08d130 = 0;
              *(byte *)(iVar4 + 199) =
                   *DAT_0e08d138 | *DAT_0e08d134 << 1 | (byte)(*DAT_0e08d118 << 2);
              thunk_FUN_0e088668(iVar5,iVar5 + -0x80,*(byte *)(iVar4 + 0xc6) + 1);
              pcVar14 = DAT_0e08d158;
              *DAT_0e08d170 = 0;
              *(undefined1 *)(iVar4 + 0x186) = 4;
              *DAT_0e08d174 = *pcVar14;
              puVar10 = DAT_0e08d178;
              iVar4 = DAT_0e08d120;
              *DAT_0e08d17c = *DAT_0e08d178;
              *pcVar14 = '\0';
              *puVar10 = 0;
              if (cVar3 == '\x01') {
                *(undefined4 *)(iVar12 + 0x504) = 1;
                *(undefined4 *)(iVar12 + 0x504) = 4;
                *(uint *)(iVar4 + 0x400) = *(uint *)(iVar4 + 0x400) & 0xfffffffb;
                *(undefined4 *)(iVar12 + 0x508) = 8;
                iVar4 = DAT_0e08d180;
                *(undefined4 *)(DAT_0e08d180 + 0x308) = 0x100000;
                *(undefined4 *)(iVar4 + 0x150) = 0;
              }
              puVar10 = DAT_0e08d184;
              *pcVar9 = '\0';
              *puVar10 = 0;
              puVar10 = DAT_0e08d188;
              *pcVar7 = '\0';
              *puVar10 = 1;
              puVar10 = DAT_0e08d18c;
              *pbVar6 = 0;
              *puVar10 = 0;
              *DAT_0e08d154 = '\0';
              *DAT_0e08d15c = '\0';
            }
          }
        }
        uVar15 = 1;
        goto LAB_0e08cf3a;
      }
      if (cVar3 != '\x04') {
        return;
      }
    }
    if (*(char *)(iVar4 + 1) == '\0') {
      if (3 < (byte)(*DAT_0e08d10c + 1)) {
        *DAT_0e08d10c = 0;
        FUN_0e08bdec();
        return;
      }
      *DAT_0e08d10c = *DAT_0e08d10c + 1;
    }
    iVar5 = DAT_0e08d114;
    iVar12 = DAT_0e08d110;
    *(undefined4 *)(DAT_0e08d110 + 0x504) = 2;
    *(undefined4 *)(iVar12 + 0x504) = 0x10;
    puVar13 = DAT_0e08d118;
    *(short *)(iVar5 + 10) = *(short *)(iVar5 + 10) + 1;
    iVar12 = DAT_0e08d11c;
    *(short *)(DAT_0e08d11c + 2) = *(short *)(DAT_0e08d11c + 2) + 1;
    *(short *)(iVar12 + 4) = *(short *)(iVar12 + 4) + 1;
    *(undefined4 *)(DAT_0e08d120 + 0x710) = 0x1c;
    if (*(char *)(iVar4 + 1) != '\0') {
      *puVar13 = *puVar13 + 1;
      iVar12 = DAT_0e08d128;
      if (*DAT_0e08d124 <= *puVar13) {
        *puVar13 = 0;
        uVar17 = (*(byte *)(iVar12 + 2) + 1) % 5;
        sVar1 = *(short *)(iVar5 + 0xe);
        *(char *)(iVar12 + 2) = (char)uVar17;
        *(short *)(iVar5 + 0xe) = sVar1 + 1;
        FUN_0e08bd40(*(undefined1 *)(DAT_0e08d12c + uVar17));
        puVar13 = extraout_r1;
      }
      *DAT_0e08d130 = 1;
    }
    uVar17 = (uint)*DAT_0e08d138 | (uint)*DAT_0e08d134 << 1 | *puVar13 << 2;
    *(char *)(iVar4 + 199) = (char)uVar17;
    thunk_FUN_0e088668(DAT_0e08d13c + 0x80,DAT_0e08d13c,*(byte *)(iVar4 + 0xc6) + 1,uVar17 & 0xff,
                       in_r3);
    uVar15 = 0;
    *(undefined1 *)(iVar4 + 0x186) = 4;
LAB_0e08cf3a:
    *DAT_0e08d140 = uVar15;
    return;
  }
  if (*(char *)(DAT_0e08d104 + 4) == '\0') {
    return;
  }
  if ((*(char *)(DAT_0e08d104 + 0x186) != '\x03') && (*(char *)(DAT_0e08d104 + 0x186) != '\x01')) {
    return;
  }
  *(undefined4 *)(DAT_0e08d408 + 0x504) = 0x10;
  *(undefined4 *)(iVar12 + 0xaed0) = DAT_0e08d428;
  bVar16 = *DAT_0e08d42c + 1;
  if (*(char *)(iVar4 + 5) == '\0') {
    if (1 < bVar16) {
      *DAT_0e08d42c = 0;
      uVar17 = *DAT_0e08d434 + 1 & 1;
      *DAT_0e08d434 = (byte)uVar17;
      iVar12 = DAT_0e08d440 + (uint)*DAT_0e08d43c * 2;
      goto LAB_0e08d3ce;
    }
  }
  else if (bVar16 != 0) {
    *DAT_0e08d42c = 0;
    uVar17 = *DAT_0e08d434 + 1 & 1;
    *DAT_0e08d434 = (byte)uVar17;
    iVar12 = DAT_0e08d438;
LAB_0e08d3ce:
    FUN_0e08bd40(*(undefined1 *)(iVar12 + uVar17));
    goto LAB_0e08d3a6;
  }
  *DAT_0e08d42c = bVar16;
LAB_0e08d3a6:
  thunk_FUN_0e088668(DAT_0e08d430 + 0x80,DAT_0e08d430,*(byte *)(iVar4 + 6) + 1);
  *(undefined1 *)(iVar4 + 0x186) = 1;
  return;
}

