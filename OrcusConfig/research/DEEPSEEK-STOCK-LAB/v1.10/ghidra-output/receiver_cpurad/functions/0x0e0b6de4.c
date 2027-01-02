
undefined4 FUN_0e0b6de4(void)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  FUN_0e0bbbe0(DAT_0e0b6e60,DAT_0e0b6e5c,0x400,DAT_0e0b6e58,0,0,0,0xfffffff8,0);
  FUN_0e0c236c(DAT_0e0b6e60,DAT_0e0b6e64);
  uVar3 = DAT_0e0b6e6c;
  for (uVar2 = DAT_0e0b6e68; uVar1 = DAT_0e0b6e74, uVar2 < uVar3; uVar2 = uVar2 + 0x18) {
    *(undefined4 *)(uVar2 + 0x14) = 0;
  }
  for (uVar3 = DAT_0e0b6e70; uVar3 < uVar1; uVar3 = uVar3 + 0x18) {
    *(undefined4 *)(uVar3 + 0x14) = 0;
  }
  return 0;
}

