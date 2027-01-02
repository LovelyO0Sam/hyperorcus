
void FUN_0e0753c0(void)

{
  uint uVar1;
  uint uVar2;
  bool bVar3;
  
  uVar1 = *(uint *)(DAT_0e0753d8 + 0x18);
  uVar2 = *(uint *)(DAT_0e0753d8 + 8);
  bVar3 = uVar1 != uVar2;
  if (bVar3) {
    uVar2 = *(uint *)(DAT_0e0753dc + 4) | 0x10000000;
    uVar1 = DAT_0e0753dc;
  }
  if (bVar3) {
    *(uint *)(uVar1 + 4) = uVar2;
  }
  return;
}

