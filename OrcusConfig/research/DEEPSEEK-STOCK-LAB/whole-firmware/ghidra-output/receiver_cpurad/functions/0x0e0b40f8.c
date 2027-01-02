
void FUN_0e0b40f8(void)

{
  uint *puVar1;
  uint uVar2;
  
  puVar1 = DAT_0e0b4180;
  uVar2 = *DAT_0e0b4180;
  *DAT_0e0b4180 = uVar2 & 0xfffeffff;
  if ((int)(uVar2 << 0xf) < 0) {
    FUN_0e0ba6ac(*DAT_0e0b4184,DAT_0e0b4188);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffffb;
  if ((int)(uVar2 << 0x1d) < 0) {
    FUN_0e0ba940(*DAT_0e0b4184,DAT_0e0b4190,DAT_0e0b418c);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xffffffef;
  if ((int)(uVar2 << 0x1b) < 0) {
    FUN_0e0ba940(*DAT_0e0b4184,DAT_0e0b4190,DAT_0e0b4194);
  }
  uVar2 = *puVar1;
  *puVar1 = uVar2 & 0xfffffeff;
  if ((int)(uVar2 << 0x17) < 0) {
    FUN_0e0ba940(*DAT_0e0b4184,DAT_0e0b4198,DAT_0e0b418c);
    return;
  }
  return;
}

