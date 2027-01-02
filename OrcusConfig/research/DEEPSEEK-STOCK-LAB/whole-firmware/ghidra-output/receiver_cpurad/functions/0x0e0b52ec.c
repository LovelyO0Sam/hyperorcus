
undefined4 FUN_0e0b52ec(void)

{
  undefined4 uVar1;
  
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x2000000) == 0) {
    uVar1 = 0x1d;
  }
  else {
    uVar1 = 0x1e;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x1000000) != 0) {
    uVar1 = 0x1f;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x100000) != 0) {
    uVar1 = 2;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x80000) != 0) {
    uVar1 = 0x21;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x40000) != 0) {
    uVar1 = 0x22;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x20000) != 0) {
    uVar1 = 0x23;
  }
  if ((*(uint *)(DAT_0e0b5344 + 0x28) & 0x10000) != 0) {
    uVar1 = 0x24;
  }
  *(uint *)(DAT_0e0b5344 + 0x28) = ~((uint)~(*(int *)(DAT_0e0b5344 + 0x28) << 0x10) >> 0x10);
  return uVar1;
}

