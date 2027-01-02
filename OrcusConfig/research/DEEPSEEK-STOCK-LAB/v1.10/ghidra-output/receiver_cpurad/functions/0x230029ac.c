
void FUN_230029ac(uint param_1)

{
  ushort *puVar1;
  short *psVar2;
  undefined1 uVar3;
  short sVar4;
  
  psVar2 = DAT_23002b78;
  puVar1 = DAT_23002b74;
  if (param_1 == 0x10) {
switchD_230029c0_caseD_1:
    *DAT_23002b74 = 0xfa;
    *psVar2 = *puVar1 << 1;
    *DAT_23002b7c = 4;
    *DAT_23002b80 = 8;
LAB_23002ad6:
    *DAT_23002b84 = (short)(1000 / (ulonglong)*puVar1) * 0xf;
    sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0xc;
    goto LAB_23002a26;
  }
  if (param_1 < 0x11) {
    if (7 < (param_1 - 1 & 0xff)) {
      return;
    }
    switch(param_1) {
    case 1:
      goto switchD_230029c0_caseD_1;
    case 2:
      *DAT_23002b74 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_23002b7c = 6;
      *DAT_23002b80 = 2;
      *DAT_23002b84 = (short)(1000 / (ulonglong)*puVar1) * 0x1e;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 3;
      goto LAB_23002ab2;
    default:
      goto switchD_230029c0_caseD_3;
    case 4:
      *DAT_23002b74 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_23002b7c = 8;
      *DAT_23002b80 = 4;
      *DAT_23002b84 = (short)(1000 / (ulonglong)*puVar1) * 0x32;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0x2f;
      break;
    case 8:
      *DAT_23002b74 = 1000;
      *psVar2 = *puVar1 << 1;
      *DAT_23002b7c = 0xc;
      *DAT_23002b80 = 8;
      *DAT_23002b84 = (short)(1000 / (ulonglong)*puVar1) * 100;
      sVar4 = (short)(1000 / (ulonglong)*puVar1) * 0x61;
    }
  }
  else {
    if (param_1 == 0x40) {
      *DAT_23002b74 = 0xfa;
      *psVar2 = *puVar1 << 1;
      *DAT_23002b7c = 4;
      uVar3 = 2;
    }
    else {
      if (param_1 != 0x80) {
        if (param_1 != 0x20) {
          return;
        }
        *DAT_23002b74 = 0xfa;
        *psVar2 = *puVar1 << 1;
        *DAT_23002b7c = 4;
        *DAT_23002b80 = 4;
        goto LAB_23002ad6;
      }
      *DAT_23002b74 = 0x7d;
      *psVar2 = *puVar1 << 1;
      *DAT_23002b7c = 4;
      uVar3 = 1;
    }
    *DAT_23002b80 = uVar3;
    *DAT_23002b84 =
         ((short)(1000 / (ulonglong)*puVar1) + (short)((int)(1000 / (ulonglong)*puVar1) << 1)) * 4;
    sVar4 = (short)(1000 / (ulonglong)*puVar1);
LAB_23002ab2:
    sVar4 = sVar4 * 9;
  }
LAB_23002a26:
  *DAT_23002b88 = sVar4;
switchD_230029c0_caseD_3:
  return;
}

