
void FUN_0e0b52cc(void)

{
  uint uVar1;
  uint uVar2;
  bool bVar3;
  
  uVar1 = *(uint *)(DAT_0e0b52e4 + 0x14);
  uVar2 = *(uint *)(DAT_0e0b52e4 + 8);
  bVar3 = uVar1 != uVar2;
  if (bVar3) {
    uVar2 = *(uint *)(DAT_0e0b52e8 + 4) | 0x10000000;
    uVar1 = DAT_0e0b52e8;
  }
  if (bVar3) {
    *(uint *)(uVar1 + 4) = uVar2;
  }
  return;
}

