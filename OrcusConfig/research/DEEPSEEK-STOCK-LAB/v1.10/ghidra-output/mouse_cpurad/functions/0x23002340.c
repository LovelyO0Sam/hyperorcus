
void FUN_23002340(char *param_1)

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
    pcVar1 = (code *)software_udf(0xff,0x23002356);
    (*pcVar1)();
  }
  uVar8 = (*(uint *)(*(int *)(DAT_23002484 + uVar6 * 4) + ((byte)param_1[2] + 0x20) * 4) & 0x3ffff)
          >> 0x10;
  switch(uVar6) {
  case 0:
    iVar7 = DAT_230024a8;
    break;
  case 1:
    iVar7 = DAT_230024a4;
    break;
  case 2:
    iVar7 = DAT_230024a0;
    break;
  default:
    goto switchD_2300236a_caseD_3;
  case 6:
    iVar7 = DAT_2300249c;
    break;
  case 7:
    iVar7 = DAT_230024ac;
    break;
  case 9:
    iVar7 = DAT_23002488;
  }
  iVar7 = iVar7 + (uint)(byte)param_1[2] * 4;
  *(uint *)(iVar7 + 0x80) = *(uint *)(iVar7 + 0x80) ^ 0x10000;
switchD_2300236a_caseD_3:
  iVar7 = DAT_2300248c;
  if ((*param_1 == '\x03') && (iVar3 = thunk_FUN_0e08031e(DAT_23002490), iVar3 != 0)) {
    iVar3 = thunk_FUN_0e08031e(DAT_23002494);
    iVar4 = DAT_23002498 + 0xc;
    *(bool *)((uint)(byte)param_1[6] * 0xc + iVar7 + 10) = *(int *)(DAT_23002498 + iVar3 * 4) != 0;
    thunk_FUN_0e08033e(iVar4,0);
  }
  uVar6 = (uint)(byte)param_1[6];
  if (*(char *)(uVar6 * 0xc + iVar7 + 10) != '\0') {
    return;
  }
  if (uVar8 == 3) {
    iVar3 = thunk_FUN_0e06c05c();
    iVar7 = DAT_230024c0;
    pbVar2 = DAT_230024bc;
    uVar6 = (uint)(byte)param_1[6];
    if ((((iVar3 == 0) ||
         ((*(byte *)(*DAT_230024b0 + 6) == uVar6 &&
          (*(char *)((uint)*(byte *)(DAT_230024b4 + 4) * 0xe9 + DAT_230024b4 + 0x17) == '\x01'))))
        || ((*(byte *)(*DAT_230024b8 + 6) == uVar6 &&
            (*(char *)((uint)*(byte *)(DAT_230024b4 + 4) * 0xe9 + DAT_230024b4 + 0x18) == '\x01'))))
       && ((iVar3 = (uint)*DAT_230024bc * 7 + uVar6 * 0x10 + DAT_230024c0,
           *(char *)(iVar3 + 2) == '\x01' && (*(byte *)(iVar3 + 4) - 1 < 5)))) {
      uVar9 = thunk_FUN_0e06fff0();
      if ((int)uVar9 == 1) {
        uVar6 = thunk_FUN_0e08031e(DAT_230024c4,(int)((ulonglong)uVar9 >> 0x20),
                                   (uint)(byte)param_1[6],
                                   (int)(char)(1 << (*(byte *)(iVar7 + (uint)*pbVar2 * 7 +
                                                                       (uint)(byte)param_1[6] * 0x10
                                                              + 4) - 1 & 0xff)));
        FUN_23004b6c((uVar6 | extraout_r3) & 0xff);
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
  FUN_23001e20(uVar6,uVar5);
  return;
}

