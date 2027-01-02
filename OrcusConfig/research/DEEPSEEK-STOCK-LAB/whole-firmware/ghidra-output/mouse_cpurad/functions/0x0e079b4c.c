
undefined4 FUN_0e079b4c(uint *param_1)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  uVar2 = *(uint *)(DAT_0e079bbc + 0x4a0);
  uVar1 = uVar2 | *(int *)(DAT_0e079bbc + 0x4a4) << 0x1b;
  uVar3 = (uVar2 & 3) >> 1;
  if ((uVar1 & DAT_0e079bc0) != 0) {
    uVar3 = uVar3 | 0x10;
  }
  if ((uVar1 & DAT_0e079bc4) != 0) {
    uVar3 = uVar3 | 0x100;
  }
  if ((int)(uVar2 << 0xf) < 0) {
    uVar3 = uVar3 | 0x80;
  }
  if ((int)(uVar2 << 0xd) < 0) {
    uVar3 = uVar3 | 0x20;
  }
  if ((uVar1 & DAT_0e079bc8) != 0) {
    uVar3 = uVar3 | 2;
  }
  if ((int)(uVar2 << 0x1c) < 0) {
    uVar3 = uVar3 | 0x20;
  }
  if ((int)(uVar2 << 0xe) < 0) {
    uVar3 = uVar3 | 0x80;
  }
  if ((int)(uVar2 << 0xb) < 0) {
    uVar3 = uVar3 | 0x80;
  }
  if ((int)(uVar2 << 10) < 0) {
    uVar3 = uVar3 | 8;
  }
  if ((int)(uVar2 << 0xc) < 0) {
    uVar3 = uVar3 | 0x800;
  }
  *param_1 = uVar3;
  return 0;
}

