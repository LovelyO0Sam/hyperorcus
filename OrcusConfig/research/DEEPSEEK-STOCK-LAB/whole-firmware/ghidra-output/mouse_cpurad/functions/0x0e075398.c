
void FUN_0e075398(void)

{
  uint uVar1;
  uint uVar2;
  bool bVar3;
  
  uVar1 = *(uint *)(DAT_0e0753b0 + 0x18);
  uVar2 = *(uint *)(DAT_0e0753b0 + 8);
  bVar3 = uVar1 != uVar2;
  if (bVar3) {
    uVar2 = *(uint *)(DAT_0e0753b4 + 4) | 0x10000000;
    uVar1 = DAT_0e0753b4;
  }
  if (bVar3) {
    *(uint *)(uVar1 + 4) = uVar2;
  }
  return;
}

