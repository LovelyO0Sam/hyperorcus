
void FUN_0e08be8c(void)

{
  ushort uVar1;
  uint uVar2;
  
  if ((*(char *)(DAT_0e08beb8 + 5) != '\0') && (uVar1 = *(ushort *)(DAT_0e08bebc + 0xe), uVar1 != 0)
     ) {
    uVar2 = *DAT_0e08bec0;
    *DAT_0e08bec0 = uVar2 + 1;
    if ((uint)uVar1 << 1 <= uVar2 + 1) {
      FUN_0e0892b0(0);
      *DAT_0e08bec4 = 0xc;
    }
  }
  return;
}

