
void FUN_0e0805e2(void)

{
  undefined1 *puVar1;
  uint uVar2;
  uint uVar3;
  
  uVar3 = 0;
  do {
    uVar2 = uVar3 & 0xff;
    uVar3 = uVar3 + 1;
    FUN_0e0745bc(uVar2);
    puVar1 = DAT_0e0746a4;
  } while (uVar3 != 7);
  DAT_0e0746a4[1] = 1;
  *puVar1 = 0;
  puVar1[3] = 0;
  puVar1[2] = 0;
  puVar1[4] = 0x18;
  puVar1[5] = 0xc;
  return;
}

