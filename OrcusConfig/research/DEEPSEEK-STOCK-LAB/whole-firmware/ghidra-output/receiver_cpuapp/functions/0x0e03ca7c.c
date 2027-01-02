
void FUN_0e03ca7c(void)

{
  uint uVar1;
  uint uVar2;
  bool bVar3;
  
  uVar1 = *(uint *)(DAT_0e03ca94 + 0x14);
  uVar2 = *(uint *)(DAT_0e03ca94 + 8);
  bVar3 = uVar1 != uVar2;
  if (bVar3) {
    uVar2 = *(uint *)(DAT_0e03ca98 + 4) | 0x10000000;
    uVar1 = DAT_0e03ca98;
  }
  if (bVar3) {
    *(uint *)(uVar1 + 4) = uVar2;
  }
  return;
}

