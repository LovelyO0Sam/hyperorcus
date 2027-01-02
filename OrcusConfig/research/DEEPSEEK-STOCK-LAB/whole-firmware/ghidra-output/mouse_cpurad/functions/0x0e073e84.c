
void FUN_0e073e84(void)

{
  uint *puVar1;
  uint uVar2;
  
  puVar1 = DAT_0e073f0c;
  uVar2 = *DAT_0e073f0c;
  *DAT_0e073f0c = uVar2 & 0xfffeffff;
  if ((int)(uVar2 << 0xf) < 0) {
    FUN_0e07c4ac(*DAT_0e073f10,DAT_0e073f14);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffffb;
  if ((int)(uVar2 << 0x1d) < 0) {
    FUN_0e07c740(*DAT_0e073f10,DAT_0e073f1c,DAT_0e073f18);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xffffffef;
  if ((int)(uVar2 << 0x1b) < 0) {
    FUN_0e07c740(*DAT_0e073f10,DAT_0e073f1c,DAT_0e073f20);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffeff;
  if ((int)(uVar2 << 0x17) < 0) {
    FUN_0e07c740(*DAT_0e073f10,DAT_0e073f24,DAT_0e073f18);
    return;
  }
  return;
}

