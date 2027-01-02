
void FUN_0e08ac58(char *param_1)

{
  code *pcVar1;
  byte *pbVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  int iVar7;
  uint extraout_r3;
  uint uVar8;
  undefined8 uVar9;
  
  uVar6 = (uint)(byte)param_1[1];
  if (9 < uVar6) {
                    /* WARNING: Does not return */
    pcVar1 = (code *)software_udf(0xff,0xe08ac6e);
    (*pcVar1)();
  }
  uVar8 = (*(uint *)(*(int *)(DAT_0e08ad9c + uVar6 * 4) + ((byte)param_1[2] + 0x20) * 4) & 0x3ffff)
          >> 0x10;
  switch(uVar6) {
  case 0:
    iVar7 = DAT_0e08adc0;
    break;
  case 1:
    iVar7 = DAT_0e08adbc;
    break;
  case 2:
    iVar7 = DAT_0e08adb8;
    break;
  default:
    goto switchD_0e08ac82_caseD_3;
  case 6:
    iVar7 = DAT_0e08adb4;
    break;
  case 7:
    iVar7 = DAT_0e08adc4;
    break;
  case 9:
    iVar7 = DAT_0e08ada0;
  }
  iVar7 = iVar7 + (uint)(byte)param_1[2] * 4;
  *(uint *)(iVar7 + 0x80) = *(uint *)(iVar7 + 0x80) ^ 0x10000;
switchD_0e08ac82_caseD_3:
  iVar7 = DAT_0e08ada4;
  if ((*param_1 == '\x03') && (iVar3 = thunk_FUN_0e0802e6(DAT_0e08ada8), iVar3 != 0)) {
    iVar3 = thunk_FUN_0e0802e6(DAT_0e08adac);
    iVar4 = DAT_0e08adb0 + 0xc;
    *(bool *)((uint)(byte)param_1[6] * 0xc + iVar7 + 10) = *(int *)(DAT_0e08adb0 + iVar3 * 4) != 0;
    thunk_FUN_0e080306(iVar4,0);
  }
  uVar6 = (uint)(byte)param_1[6];
  if (*(char *)(uVar6 * 0xc + iVar7 + 10) != '\0') {
    return;
  }
  if (uVar8 == 3) {
    iVar3 = thunk_FUN_0e06c138();
    iVar7 = DAT_0e08add8;
    pbVar2 = DAT_0e08add4;
    uVar6 = (uint)(byte)param_1[6];
    if ((((iVar3 == 0) ||
         ((*(byte *)(*DAT_0e08adc8 + 6) == uVar6 &&
          (*(char *)((uint)*(byte *)(DAT_0e08adcc + 4) * 0xe9 + DAT_0e08adcc + 0x17) == '\x01'))))
        || ((*(byte *)(*DAT_0e08add0 + 6) == uVar6 &&
            (*(char *)((uint)*(byte *)(DAT_0e08adcc + 4) * 0xe9 + DAT_0e08adcc + 0x18) == '\x01'))))
       && ((iVar3 = (uint)*DAT_0e08add4 * 7 + uVar6 * 0x10 + DAT_0e08add8,
           *(char *)(iVar3 + 2) == '\x01' && (*(byte *)(iVar3 + 4) - 1 < 5)))) {
      uVar9 = thunk_FUN_0e06ffc8();
      if ((int)uVar9 == 1) {
        uVar6 = thunk_FUN_0e0802e6(DAT_0e08addc,(int)((ulonglong)uVar9 >> 0x20),
                                   (uint)(byte)param_1[6],
                                   (int)(char)(1 << (*(byte *)(iVar7 + (uint)*pbVar2 * 7 +
                                                                       (uint)(byte)param_1[6] * 0x10
                                                              + 4) - 1 & 0xff)));
        FUN_0e08d484((uVar6 | extraout_r3) & 0xff);
      }
    }
    uVar5 = 0;
    uVar6 = (uint)(byte)param_1[6];
  }
  else {
    if (uVar8 != 2) {
      return;
    }
    uVar5 = 1;
  }
  FUN_0e08a738(uVar6,uVar5);
  return;
}

