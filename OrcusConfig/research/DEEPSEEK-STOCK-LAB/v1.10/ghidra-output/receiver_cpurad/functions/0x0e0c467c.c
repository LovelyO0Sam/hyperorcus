
void FUN_0e0c467c(void)

{
  char cVar1;
  int iVar2;
  uint *puVar3;
  uint *puVar4;
  undefined1 *puVar5;
  int iVar6;
  undefined1 extraout_r1;
  uint uVar7;
  int extraout_r1_00;
  uint uVar8;
  
  puVar3 = DAT_0e0c47d4;
  iVar6 = DAT_0e0c47c8;
  cVar1 = *(char *)(DAT_0e0c47c8 + 0x189);
  switch(cVar1) {
  case '\x01':
  case '\x03':
    if (*(char *)(DAT_0e0c47c8 + 8) == '\0') {
      if (1 < (byte)(*DAT_0e0c47f8 + 1)) {
        *DAT_0e0c47f8 = 0;
        uVar7 = *DAT_0e0c47fc + 1 & 1;
        *DAT_0e0c47fc = (byte)uVar7;
        iVar6 = DAT_0e0c4808 + (uint)*(byte *)(DAT_0e0c4804 + 0xe) * 2;
        goto LAB_0e0c4792;
      }
      *DAT_0e0c47f8 = *DAT_0e0c47f8 + 1;
    }
    else {
      *DAT_0e0c47f8 = 0;
      uVar7 = *DAT_0e0c47fc + 1 & 1;
      *DAT_0e0c47fc = (byte)uVar7;
      iVar6 = DAT_0e0c4800;
LAB_0e0c4792:
      FUN_0e0c4574(*(undefined1 *)(iVar6 + uVar7));
      iVar6 = extraout_r1_00;
    }
    *(undefined1 *)(iVar6 + 0x189) = 1;
    break;
  case '\x04':
  case '\x06':
    if (*(char *)(DAT_0e0c47c8 + 4) == '\0') {
      if (3 < (byte)(*DAT_0e0c47cc + 1)) {
        *DAT_0e0c47cc = 0;
        FUN_0e0c463c();
        return;
      }
      *DAT_0e0c47cc = *DAT_0e0c47cc + 1;
    }
    iVar2 = DAT_0e0c47d0;
    if (cVar1 == '\x04') {
      *(uint *)(DAT_0e0c47d0 + 0x400) = *(uint *)(DAT_0e0c47d0 + 0x400) & 0xfffffffe;
      *(undefined4 *)(iVar2 + 0xc) = 1;
      *(undefined4 *)(iVar2 + 4) = 1;
      *(undefined4 *)(iVar2 + 0x218) = 0;
      *(undefined4 *)(iVar2 + 0x20c) = 0;
      *(undefined1 *)(iVar6 + 0x189) = 6;
    }
    iVar6 = FUN_0e0c43e0();
    puVar4 = DAT_0e0c47d8;
    puVar3 = DAT_0e0c47d4;
    uVar7 = *DAT_0e0c47d4;
    *DAT_0e0c47d4 = iVar6 + uVar7;
    puVar5 = DAT_0e0c47dc;
    if (iVar6 + uVar7 < *puVar4) {
      *DAT_0e0c47dc = 0;
    }
    else {
      *puVar3 = 0;
      iVar6 = DAT_0e0c47e4;
      *DAT_0e0c47e0 = 0;
      *puVar5 = 1;
      uVar7 = (*(byte *)(iVar6 + 2) + 1) % 5;
      *(char *)(iVar6 + 2) = (char)uVar7;
      *(short *)(DAT_0e0c47e8 + 0x10) = *(short *)(DAT_0e0c47e8 + 0x10) + 1;
      puVar5 = DAT_0e0c47f0;
      *DAT_0e0c47f0 = *(undefined1 *)(DAT_0e0c47ec + uVar7);
      FUN_0e0c4574(*puVar5);
      *DAT_0e0c47f4 = extraout_r1;
    }
    break;
  case '\b':
    uVar8 = *DAT_0e0c47d4;
    uVar7 = *DAT_0e0c47d8;
    *DAT_0e0c47d4 = uVar8 + 1;
    if (uVar7 <= uVar8 + 1) {
      *puVar3 = 0;
      uVar7 = (*(byte *)(DAT_0e0c47e4 + 2) + 1) % 5;
      *(char *)(DAT_0e0c47e4 + 2) = (char)uVar7;
      *(short *)(DAT_0e0c47e8 + 0x10) = *(short *)(DAT_0e0c47e8 + 0x10) + 1;
      puVar5 = DAT_0e0c47f0;
      *DAT_0e0c47f0 = *(undefined1 *)(DAT_0e0c47ec + uVar7);
      FUN_0e0c4574(*puVar5);
      *DAT_0e0c47dc = 1;
    }
  }
  return;
}

