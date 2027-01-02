
undefined1 * FUN_0e0b2474(void)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  undefined1 uStack00000000;
  
  pbVar3 = DAT_0e0b24b4;
  if (*(int *)(DAT_0e0b24b0 + 0x140) == 1) {
    *(undefined4 *)(DAT_0e0b24b0 + 0x140) = 0;
    bVar1 = *pbVar3;
    bVar2 = *DAT_0e0b24b8;
    *pbVar3 = bVar1 + 1;
    if (bVar2 <= (byte)(bVar1 + 1)) {
      *pbVar3 = 0;
    }
  }
  FUN_0e0b52cc();
  return &uStack00000000;
}

