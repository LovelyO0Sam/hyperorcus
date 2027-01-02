
void FUN_0e0b2d98(void)

{
  undefined1 *puVar1;
  undefined1 *puVar2;
  undefined4 uVar3;
  int iVar4;
  
  uVar3 = DAT_0e0b2e24;
  puVar2 = DAT_0e0b2e20;
  puVar1 = DAT_0e0b2e18;
  if (DAT_0e0b2e18[5] != '\0') {
    if (DAT_0e0b2e18[5] == -0x80) {
      DAT_0e0b2e18[6] = *(undefined1 *)(DAT_0e0b2e1c + 3);
    }
    else {
      *DAT_0e0b2e18 = 0xa3;
    }
    return;
  }
  if (DAT_0e0b2e18[6] == '\x01') {
    *DAT_0e0b2e20 = 0;
    puVar2[1] = 5;
    while (iVar4 = FUN_0e0bb370(uVar3,puVar2,0,0), iVar4 != 0) {
      FUN_0e0bc250(0x3f,0);
    }
  }
  else {
    if (DAT_0e0b2e18[6] != '\0') {
      return;
    }
    *DAT_0e0b2e20 = 0;
    puVar2[1] = 4;
    while (iVar4 = FUN_0e0bb370(uVar3,puVar2,0,0), iVar4 != 0) {
      FUN_0e0bc250(0x3f,0);
    }
  }
  *(undefined1 *)(DAT_0e0b2e1c + 3) = puVar1[6];
  FUN_0e0b3b10(2,0);
  return;
}

