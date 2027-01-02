
void FUN_0e08c4d8(void)

{
  byte bVar1;
  byte bVar2;
  undefined1 uVar3;
  byte bVar4;
  undefined2 uVar5;
  undefined2 uVar6;
  byte bVar7;
  
  bVar1 = *DAT_0e08c5ec;
  if (bVar1 == 0x10) {
switchD_0e08c4f0_caseD_1:
    bVar2 = 0x20;
    *DAT_0e08c5f0 = 0xfa;
    *DAT_0e08c5f4 = 4;
    bVar4 = 8;
LAB_0e08c59c:
    uVar3 = 2;
    uVar6 = 0x3c;
    uVar5 = 0x30;
    bVar7 = 2;
  }
  else {
    bVar2 = bVar1;
    if (bVar1 < 0x11) {
      if (7 < (byte)(bVar1 - 1)) {
        return;
      }
      bVar4 = bVar1;
      switch(bVar1) {
      case 1:
        goto switchD_0e08c4f0_caseD_1;
      case 2:
        *DAT_0e08c5f0 = 1000;
        bVar2 = 8;
        *DAT_0e08c5f4 = 6;
        uVar6 = 0x1e;
        uVar3 = 4;
        uVar5 = 0x1b;
        bVar7 = bVar1;
        break;
      default:
        goto switchD_0e08c4f0_caseD_3;
      case 4:
        bVar2 = 8;
        *DAT_0e08c5f0 = 1000;
        uVar3 = 2;
        *DAT_0e08c5f4 = 8;
        uVar6 = 0x32;
        uVar5 = 0x2f;
        bVar7 = 2;
        break;
      case 8:
        *DAT_0e08c5f0 = 1000;
        uVar6 = 100;
        *DAT_0e08c5f4 = 0xc;
        uVar3 = 2;
        uVar5 = 0x61;
        bVar7 = 2;
      }
    }
    else if (bVar1 == 0x40) {
      *DAT_0e08c5f0 = 0xfa;
      uVar6 = 0x30;
      *DAT_0e08c5f4 = 4;
      uVar5 = 0x24;
      uVar3 = 2;
      bVar7 = 2;
      bVar4 = 2;
      bVar2 = 0x20;
    }
    else {
      if (bVar1 != 0x80) {
        if (bVar1 != 0x20) {
          return;
        }
        *DAT_0e08c5f0 = 0xfa;
        bVar4 = 4;
        *DAT_0e08c5f4 = 4;
        goto LAB_0e08c59c;
      }
      *DAT_0e08c5f0 = 0x7d;
      uVar6 = 0x60;
      *DAT_0e08c5f4 = 4;
      uVar3 = 3;
      uVar5 = 0x48;
      bVar7 = 1;
      bVar4 = 1;
      bVar2 = 0x40;
    }
  }
  *DAT_0e08c5f8 = bVar4;
  *DAT_0e08c5fc = uVar3;
  *DAT_0e08c600 = bVar2;
  *DAT_0e08c604 = bVar7;
  *DAT_0e08c608 = uVar6;
  *DAT_0e08c60c = uVar5;
  *DAT_0e08c610 = bVar1;
  *DAT_0e08c614 = 0xfa;
  if (*(code **)(DAT_0e08c618 + 0x4c) != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e08c552. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (**(code **)(DAT_0e08c618 + 0x4c))();
    return;
  }
switchD_0e08c4f0_caseD_3:
  return;
}

