
void FUN_0e073eac(void)

{
  uint *puVar1;
  uint uVar2;
  
  puVar1 = DAT_0e073f34;
  uVar2 = *DAT_0e073f34;
  *DAT_0e073f34 = uVar2 & 0xfffeffff;
  if ((int)(uVar2 << 0xf) < 0) {
    FUN_0e07c4e4(*DAT_0e073f38,DAT_0e073f3c);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffffb;
  if ((int)(uVar2 << 0x1d) < 0) {
    FUN_0e07c778(*DAT_0e073f38,DAT_0e073f44,DAT_0e073f40);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xffffffef;
  if ((int)(uVar2 << 0x1b) < 0) {
    FUN_0e07c778(*DAT_0e073f38,DAT_0e073f44,DAT_0e073f48);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffeff;
  if ((int)(uVar2 << 0x17) < 0) {
    FUN_0e07c778(*DAT_0e073f38,DAT_0e073f4c,DAT_0e073f40);
    return;
  }
  return;
}

