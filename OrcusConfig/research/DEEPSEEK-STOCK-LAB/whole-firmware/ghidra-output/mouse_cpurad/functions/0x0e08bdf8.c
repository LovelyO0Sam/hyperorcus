
void FUN_0e08bdf8(void)

{
  byte bVar1;
  undefined1 uVar2;
  ushort uVar3;
  int iVar4;
  byte *pbVar5;
  int iVar6;
  undefined1 *puVar7;
  byte *pbVar8;
  undefined4 *puVar9;
  char *pcVar10;
  char *pcVar11;
  char *pcVar12;
  ushort *puVar13;
  uint uVar14;
  int iVar15;
  undefined4 extraout_r1;
  int iVar16;
  undefined4 uVar17;
  int iVar18;
  undefined8 uVar19;
  
  iVar4 = DAT_0e08c01c;
  iVar15 = DAT_0e08c018;
  if (*(int *)(DAT_0e08c018 + 0x21c) == 1) {
    *(undefined4 *)(DAT_0e08c018 + 0x21c) = 0;
    iVar16 = DAT_0e08c330;
    pcVar12 = DAT_0e08c32c;
    pcVar11 = DAT_0e08c328;
    pcVar10 = DAT_0e08c068;
    pbVar5 = DAT_0e08c02c;
    switch(*(undefined1 *)(iVar4 + 0x186)) {
    case 1:
      *(undefined1 *)(iVar4 + 0x186) = 3;
      break;
    case 3:
      if ((*(int *)(iVar15 + 0xe0c) == 1) && (*(uint *)(iVar15 + 0xe10) == (uint)*DAT_0e08c02c)) {
        uVar17 = thunk_FUN_0e0885fc(DAT_0e08c030 + -0x40,DAT_0e08c030,*(byte *)(iVar4 + 0x86) + 1);
        if (*(char *)(iVar4 + 5) == '\0') {
          if ((*(char *)(iVar4 + 0x46) != '\n') || (*(char *)(iVar4 + 0x47) != -0x53)) break;
          uVar19 = FUN_0e08bcd4(8,0);
          iVar6 = DAT_0e08c060;
          iVar16 = DAT_0e08c020;
          uVar17 = (undefined4)((ulonglong)uVar19 >> 0x20);
          *(int *)(DAT_0e08c020 + 0x504) = (int)uVar19;
          iVar18 = iVar6 + 0xfe;
          *(int *)(iVar16 + 0x6548) = *(int *)(iVar16 + 0x654c) + -0x11;
          *(undefined4 *)(iVar16 + 0x6544) = uVar17;
          *(undefined4 *)(iVar16 + 0x6550) = uVar17;
          puVar7 = DAT_0e08c038;
          *(char *)(iVar4 + 0x186) = (char)uVar19;
          *puVar7 = 1;
          puVar9 = DAT_0e08c048;
          *DAT_0e08c048 = *(undefined4 *)(iVar4 + 0x48);
          uVar2 = *(undefined1 *)puVar9;
          *(undefined1 *)(puVar9 + 1) = *(undefined1 *)(iVar6 + 4);
          pbVar8 = DAT_0e08c064;
          *(char *)(DAT_0e08c04c + 2) = (char)((ulonglong)uVar19 >> 0x20);
          bVar1 = *(byte *)(DAT_0e08c050 + (uint)*pbVar8);
          *pbVar5 = bVar1;
          *(uint *)(iVar15 + 0xe3c) = (uint)bVar1;
          *(int *)(iVar15 + 0xe40) = 1 << (uint)bVar1;
          FUN_0e08bc50(uVar2);
        }
        else {
          if ((*(char *)(iVar4 + 0x46) != '\v') || (*(char *)(iVar4 + 0x47) != -0x53)) break;
          FUN_0e08bcd4(uVar17,*(char *)(iVar4 + 5));
          iVar6 = DAT_0e08c034;
          *(undefined4 *)(DAT_0e08c020 + 0x504) = 8;
          puVar7 = DAT_0e08c038;
          *(undefined1 *)(iVar4 + 0x186) = 8;
          iVar16 = DAT_0e08c028;
          *puVar7 = 1;
          iVar18 = iVar6 + 0xfd;
          *(int *)(iVar16 + 0x548) = *(int *)(iVar16 + 0x54c) + -0x11;
          *(undefined4 *)(iVar16 + 0x544) = 0;
          *(undefined4 *)(iVar16 + 0x550) = 0;
          pbVar8 = DAT_0e08c040;
          *DAT_0e08c03c = 0;
          *DAT_0e08c044 = 0;
          bVar1 = *(byte *)(iVar4 + 0x48);
          uVar17 = *(undefined4 *)(iVar4 + 0x49);
          *pbVar8 = bVar1;
          puVar9 = DAT_0e08c048;
          *DAT_0e08c048 = uVar17;
          *(undefined1 *)(puVar9 + 1) = *(undefined1 *)(iVar6 + 4);
          *(undefined1 *)(DAT_0e08c04c + 2) = 0;
          uVar2 = *(undefined1 *)puVar9;
          bVar1 = *(byte *)(DAT_0e08c050 + (uint)bVar1);
          *pbVar5 = bVar1;
          *(uint *)(iVar15 + 0xe3c) = (uint)bVar1;
          *(int *)(iVar15 + 0xe40) = 1 << (uint)bVar1;
          FUN_0e08bc50(uVar2);
        }
        *(int *)(iVar15 + 0xed0) = iVar18;
        FUN_0e088cd4();
        *(uint *)(iVar15 + 0x710) = (uint)*(byte *)(DAT_0e08c058 + (uint)*DAT_0e08c054);
        FUN_0e08bcec();
        *DAT_0e08c05c = extraout_r1;
      }
      else {
        *(undefined4 *)(DAT_0e08c018 + 0x10) = 1;
      }
      break;
    case 4:
      if (*DAT_0e08c068 == '\0') {
        *(undefined1 *)(iVar4 + 0x186) = 6;
        if (*DAT_0e08c024 == '\x02') {
          *(undefined4 *)(DAT_0e08c020 + 0x504) = 8;
        }
      }
      else {
        *(uint *)(DAT_0e08c018 + 0x400) = *(uint *)(DAT_0e08c018 + 0x400) & 0xfffdffff;
        *(undefined1 *)(iVar4 + 0x186) = 8;
        *pcVar10 = '\0';
      }
      break;
    case 6:
      if ((*(int *)(iVar15 + 0xe0c) == 1) && (*(uint *)(iVar15 + 0xe10) == (uint)*DAT_0e08c324)) {
        if (*DAT_0e08c328 == '\x01') {
          if (*(char *)(iVar4 + 0x148) != -0x58) {
            if (*DAT_0e08c32c == '\x01') {
              *(undefined4 *)(DAT_0e08c330 + 0x504) = 1;
              *(undefined4 *)(iVar16 + 0x504) = 4;
              *(uint *)(iVar15 + 0x400) = *(uint *)(iVar15 + 0x400) & 0xfffffffb;
              *(undefined4 *)(iVar16 + 0x508) = 8;
              *(undefined4 *)(iVar16 + 0x6308) = 0x100000;
              *(undefined4 *)(iVar16 + 0x6150) = 0;
            }
            puVar7 = DAT_0e08c334;
            *pcVar12 = '\0';
            *puVar7 = 0;
            *DAT_0e08c338 = 0;
          }
          *(undefined4 *)(DAT_0e08c330 + 0x508) = 2;
        }
        else if (*DAT_0e08c328 == '\x02') {
          *(uint *)(iVar15 + 0x400) = *(uint *)(iVar15 + 0x400) & 0xfffffffb;
          *(undefined4 *)(iVar15 + 0x10) = 1;
          iVar15 = DAT_0e08c330;
          *(undefined4 *)(DAT_0e08c330 + 0x508) = 8;
          *(undefined4 *)(iVar15 + 0x508) = 2;
          if (*(char *)(iVar4 + 0x148) != -0x58) {
            *DAT_0e08c32c = '\0';
            *DAT_0e08c334 = 0;
            *DAT_0e08c338 = 0;
          }
        }
        iVar16 = DAT_0e08c344;
        pbVar5 = DAT_0e08c340;
        iVar15 = DAT_0e08c33c;
        *(short *)(DAT_0e08c33c + 8) = *(short *)(DAT_0e08c33c + 8) + 1;
        pbVar8 = DAT_0e08c348;
        *(short *)(pbVar5 + 2) = *(short *)(pbVar5 + 2) + 1;
        *(uint *)(DAT_0e08c34c + 0x710) = (uint)*(byte *)(iVar16 + (uint)*pbVar5);
        *DAT_0e08c350 = 1;
        *(undefined1 *)(iVar4 + 0x186) = 8;
        bVar1 = *pbVar8;
        if (((bVar1 + 1 ^ *(byte *)(iVar4 + 0x147)) & 1) == 0) {
          *pbVar8 = bVar1 ^ 1;
          *(short *)(iVar15 + 0xc) = *(short *)(iVar15 + 0xc) + 1;
          pcVar10 = DAT_0e08c358;
          pbVar8 = DAT_0e08c354;
          if ((*DAT_0e08c354 != 0) && (*DAT_0e08c358 != '\0')) {
            if (2 < *DAT_0e08c354) {
              *DAT_0e08c35c = 0;
            }
            *pbVar8 = 0;
            *pcVar10 = '\0';
          }
          *DAT_0e08c360 = 0;
        }
        puVar13 = DAT_0e08c368;
        pbVar8 = DAT_0e08c364;
        bVar1 = *DAT_0e08c364 ^ *(byte *)(iVar4 + 0x147) >> 1;
        uVar14 = bVar1 & 1;
        if ((bVar1 & 1) == 0) {
          if (*(char *)(iVar4 + 0x148) == -0x56) {
            *DAT_0e08c364 = *DAT_0e08c364 ^ 1;
            iVar15 = DAT_0e08c36c;
            *(uint *)(DAT_0e08c36c + 0x54c) = (uint)*puVar13 + (uint)*(byte *)(iVar4 + 0x149);
            *(int *)(iVar15 + 0x548) = *(int *)(iVar15 + 0x54c) + -0x11;
            *(int *)(iVar15 + 0x544) = *(int *)(iVar15 + 0x54c) + -0x10;
            *(uint *)(iVar15 + 0x540) = uVar14;
            *(uint *)(iVar15 + 0x550) = uVar14;
            *(int *)(iVar15 + 0x554) = *(int *)(iVar15 + 0x54c) + -0x2f;
            *(int *)(iVar15 + 0x558) = *(int *)(iVar15 + 0x54c) + -10;
            *DAT_0e08c360 = 1;
          }
          else if ((*(char *)(iVar4 + 0x148) != -0x58) && (iVar15 = FUN_0e08d7b0(), iVar15 == 0)) {
            uVar17 = *(undefined4 *)(iVar4 + 0x148);
            *pbVar8 = *pbVar8 ^ 1;
            puVar9 = DAT_0e08c394;
            *DAT_0e08c394 = uVar17;
            *(undefined1 *)(puVar9 + 1) = *(undefined1 *)(DAT_0e08c398 + 4);
            *(undefined1 *)((int)puVar9 + -1) = 5;
            if (*(code **)(DAT_0e08c38c + 0x50) != (code *)0x0) {
              (**(code **)(DAT_0e08c38c + 0x50))();
            }
          }
        }
        if (*DAT_0e08c370 == '\0') {
          *DAT_0e08c374 = 0;
        }
        if (*(char *)(iVar4 + 1) == '\0') {
          *(undefined1 *)(iVar4 + 1) = 1;
          FUN_0e088cd4(0);
          *(uint *)(DAT_0e08c34c + 0x710) = (uint)*(byte *)(iVar16 + (uint)*pbVar5);
          uVar19 = FUN_0e08bcec();
          iVar15 = DAT_0e08c330;
          iVar16 = (int)((ulonglong)uVar19 >> 0x20);
          if (*pcVar11 == '\x01') {
            *(undefined4 *)(DAT_0e08c330 + 0x504) = 1;
            *(undefined4 *)(iVar15 + 0x504) = 4;
            *(uint *)(iVar16 + 0x400) = *(uint *)(iVar16 + 0x400) & 0xfffffffb;
            *(undefined4 *)(iVar15 + 0x508) = 8;
            *(int *)(DAT_0e08c36c + 0x550) = (int)uVar19;
          }
          else if (*pcVar11 == '\x02') {
            *(undefined4 *)(DAT_0e08c330 + 0x508) = 4;
            *(undefined4 *)(iVar15 + 0x508) = 1;
            *(undefined4 *)(iVar15 + 0x6304) = 0x100000;
            uVar3 = *DAT_0e08c368;
            *(uint *)(iVar15 + 0x6540) = uVar3 - 0x29;
            *(uint *)(iVar15 + 0x6550) = uVar3 - 0x3f;
            *(int *)(iVar15 + 0x6544) = (int)uVar19;
          }
          uVar17 = DAT_0e08c378;
          *DAT_0e08c32c = '\x01';
          *DAT_0e08c334 = 0;
          *DAT_0e08c338 = 0;
          iVar15 = FUN_0e088918(uVar17);
          if (iVar15 != 0) {
            FUN_0e08892e(DAT_0e08c378);
          }
          FUN_0e08892e(DAT_0e08c37c,1);
          puVar7 = DAT_0e08c388;
          uVar17 = DAT_0e08c384;
          if (*(char *)(iVar4 + 5) != '\0') {
            uVar2 = *DAT_0e08c380;
            *(undefined1 *)(iVar4 + 5) = 0;
            *puVar7 = uVar2;
            iVar15 = DAT_0e08c38c;
            *(undefined1 *)(DAT_0e08c38c + 0xb) = uVar2;
            *(undefined4 *)(iVar15 + 0x18) = *(undefined4 *)(iVar15 + 0x1c);
            FUN_0e08bdd8(uVar17);
            FUN_0e08892e();
            FUN_0e08892e(DAT_0e08c390,0);
          }
        }
      }
    }
  }
  iVar15 = DAT_0e08c018;
  if (*(int *)(DAT_0e08c018 + 0x208) == 1) {
    *(undefined4 *)(DAT_0e08c018 + 0x208) = 0;
    *(undefined4 *)(DAT_0e08c020 + 0x508) = 0x10;
  }
  if (*(int *)(iVar15 + 0x20c) == 1) {
    if (((*(char *)(DAT_0e08c01c + 0x186) == '\x06') && (*DAT_0e08c024 == '\x01')) &&
       (*(int *)(DAT_0e08c028 + 0x300) << 0xb < 0)) {
      *(uint *)(iVar15 + 0x400) = *(uint *)(iVar15 + 0x400) & 0xfffffffb;
      iVar15 = DAT_0e08c020;
      *(undefined4 *)(DAT_0e08c020 + 0x508) = 8;
      *(undefined4 *)(iVar15 + 0x504) = 1;
      *(undefined4 *)(iVar15 + 0x504) = 4;
    }
    *(undefined4 *)(DAT_0e08c018 + 0x20c) = 0;
  }
  return;
}

