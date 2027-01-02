
void FUN_0e0c4cc8(uint param_1)

{
  ushort *puVar1;
  short *psVar2;
  undefined1 uVar3;
  short sVar4;
  
  psVar2 = DAT_0e0c4e94;
  puVar1 = DAT_0e0c4e90;
  if (param_1 == 0x10) {
switchD_0e0c4cdc_caseD_1:
    *DAT_0e0c4e90 = 0xfa;
    *psVar2 = *puVar1 << 1;
    *DAT_0e0c4e98 = 4;
    *DAT_0e0c4e9c = 8;
LAB_0e0c4df2:
    *DAT_0e0c4ea0 = (short)(1000 / (ulonglong)*puVar1) * 0xf;
    sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0xc;
    goto LAB_0e0c4d42;
  }
  if (param_1 < 0x11) {
    if (7 < (param_1 - 1 & 0xff)) {
      return;
    }
    switch(param_1) {
    case 1:
      goto switchD_0e0c4cdc_caseD_1;
    case 2:
      *DAT_0e0c4e90 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_0e0c4e98 = 6;
      *DAT_0e0c4e9c = 2;
      *DAT_0e0c4ea0 = (short)(1000 / (ulonglong)*puVar1) * 0x1e;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 3;
      goto LAB_0e0c4dce;
    default:
      goto switchD_0e0c4cdc_caseD_3;
    case 4:
      *DAT_0e0c4e90 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_0e0c4e98 = 8;
      *DAT_0e0c4e9c = 4;
      *DAT_0e0c4ea0 = (short)(1000 / (ulonglong)*puVar1) * 0x32;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0x2f;
      break;
    case 8:
      *DAT_0e0c4e90 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_0e0c4e98 = 0xc;
      *DAT_0e0c4e9c = 8;
      *DAT_0e0c4ea0 = (short)(1000 / (ulonglong)*puVar1) * 100;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0x61;
    }
  }
  else {
    if (param_1 == 0x40) {
      *DAT_0e0c4e90 = 0xfa;
      *psVar2 = *puVar1 << 1;
      *DAT_0e0c4e98 = 4;
      uVar3 = 2;
    }
    else {
      if (param_1 != 0x80) {
        if (param_1 != 0x20) {
          return;
        }
        *DAT_0e0c4e90 = 0xfa;
        *psVar2 = *puVar1 << 1;
        *DAT_0e0c4e98 = 4;
        *DAT_0e0c4e9c = 4;
        goto LAB_0e0c4df2;
      }
      *DAT_0e0c4e90 = 0x7d;
      *psVar2 = *puVar1 << 1;
      *DAT_0e0c4e98 = 4;
      uVar3 = 1;
    }
    *DAT_0e0c4e9c = uVar3;
    *DAT_0e0c4ea0 =
         ((short)(1000 / (ulonglong)*puVar1) + (short)((int)(1000 / (ulonglong)*puVar1) << 1)) * 4;
    sVar4 = (short)(1000 / (ulonglong)*puVar1);
LAB_0e0c4dce:
    sVar4 = sVar4 * 9;
  }
LAB_0e0c4d42:
  *DAT_0e0c4ea4 = sVar4;
switchD_0e0c4cdc_caseD_3:
  return;
}

