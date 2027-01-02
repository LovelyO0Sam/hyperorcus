
undefined4 FUN_0e067c24(void)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  undefined1 *puVar4;
  byte *pbVar5;
  undefined4 uVar6;
  int iVar7;
  uint uVar8;
  code *pcVar9;
  
  iVar2 = DAT_0e067d10;
  pcVar1 = DAT_0e067d0c;
  if (*DAT_0e067d0c == '\0') {
    pbVar5 = (byte *)(DAT_0e067d10 + 0x17);
    *DAT_0e067d14 = *(undefined1 *)(DAT_0e067d10 + 0xb);
    puVar4 = DAT_0e067d1c;
    iVar3 = DAT_0e067d18;
    uVar8 = 0xffff;
    iVar7 = 0;
    do {
      pbVar5 = pbVar5 + 1;
      uVar8 = ((uVar8 & 0xff) << 8 | uVar8 >> 8) ^ (uint)*pbVar5;
      uVar8 = uVar8 ^ (uVar8 & 0xff) >> 4;
      uVar8 = uVar8 ^ (uVar8 & 0xf) << 0xc;
      iVar7 = iVar7 + 1;
      uVar8 = uVar8 ^ (uVar8 & 0xff) << 5;
    } while (iVar7 != 4);
    uVar8 = uVar8 + (uVar8 >> 8) & 0xff;
    *DAT_0e067d1c = *(undefined1 *)(DAT_0e067d18 + uVar8 % 0x27);
    puVar4[1] = *(undefined1 *)(iVar3 + (uVar8 + 0x14) % 0x27);
    puVar4[2] = *(undefined1 *)(iVar3 + (uVar8 + 10) % 0x27);
    puVar4[3] = *(undefined1 *)(iVar3 + (uVar8 + 0x1e) % 0x27);
    FUN_0e067840();
    FUN_0e067ad0();
    FUN_0e067a4c();
    pcVar1[0x186] = '\0';
    thunk_FUN_0e07e0bc(DAT_0e067d20);
    uVar6 = DAT_0e067d24;
    *pcVar1 = '\x01';
    FUN_0e0677b2(uVar6,0);
    FUN_0e0677b2(DAT_0e067d28);
    FUN_0e0677b2(DAT_0e067d2c);
    FUN_0e0677b2(DAT_0e067d30);
    FUN_0e0677b2(DAT_0e067d34);
    if (*(char *)(iVar2 + 10) == '\0') {
      (*DAT_0e067d38)();
    }
    else {
      FUN_0e068098();
    }
    pcVar9 = *(code **)(iVar2 + 0x20);
    if (pcVar9 != (code *)0x0) {
      (*pcVar9)();
    }
    uVar6 = 1;
  }
  else {
    uVar6 = 4;
  }
  return uVar6;
}

