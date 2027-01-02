
void FUN_23003ad0(void)

{
  byte bVar1;
  byte bVar2;
  undefined1 uVar3;
  uint uVar4;
  undefined1 uVar5;
  undefined2 uVar6;
  undefined2 uVar7;
  undefined1 uVar8;
  
  bVar1 = *DAT_23003be4;
  uVar4 = (uint)bVar1;
  if (uVar4 == 0x10) {
    bVar2 = 0x20;
    *DAT_23003be8 = 0xfa;
    *DAT_23003bec = 4;
    uVar5 = 8;
  }
  else {
    if (uVar4 < 0x11) {
      if (7 < (uVar4 - 1 & 0xff)) {
        return;
      }
      if (uVar4 - 1 < 8) {
                    /* WARNING: Could not recover jumptable at 0x23003ae8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        (*(code *)(&switchD_23003ae8::switchdataD_23003aec + (uint)*(byte *)(uVar4 + 0x23003aeb) * 2
                  ))();
        return;
      }
      return;
    }
    if (uVar4 == 0x40) {
      bVar2 = 0x20;
      *DAT_23003be8 = 0xfa;
      uVar7 = 0x30;
      *DAT_23003bec = 4;
      uVar5 = 2;
      uVar6 = 0x24;
      uVar3 = 2;
      uVar8 = 2;
      goto LAB_23003b1e;
    }
    if (uVar4 == 0x80) {
      bVar2 = 0x40;
      *DAT_23003be8 = 0x7d;
      uVar7 = 0x60;
      *DAT_23003bec = 4;
      uVar5 = 1;
      uVar3 = 3;
      uVar8 = 1;
      uVar6 = 0x48;
      goto LAB_23003b1e;
    }
    if (uVar4 != 0x20) {
      return;
    }
    *DAT_23003be8 = 0xfa;
    uVar5 = 4;
    *DAT_23003bec = 4;
    bVar2 = bVar1;
  }
  uVar3 = 2;
  uVar8 = 2;
  uVar7 = 0x3c;
  uVar6 = 0x30;
LAB_23003b1e:
  *DAT_23003bf0 = uVar5;
  *DAT_23003bf4 = uVar3;
  *DAT_23003bf8 = bVar2;
  *DAT_23003bfc = uVar8;
  *DAT_23003c00 = uVar7;
  *DAT_23003c04 = uVar6;
  *DAT_23003c08 = bVar1;
  *DAT_23003c0c = 0xfa;
  if (*(code **)(DAT_23003c10 + 0x4c) == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x23003b4a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(DAT_23003c10 + 0x4c))();
  return;
}

