
void FUN_0e0bc4b8(undefined4 param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  
  bVar1 = *(byte *)(DAT_0e0bc4f4 + 0x10);
  iVar3 = DAT_0e0bc4f8 + (uint)bVar1 * 0x18;
  FUN_0e0c25a8(iVar3);
  *(undefined1 *)(DAT_0e0bc4fc + (uint)bVar1) = 0;
  iVar2 = FUN_0e0bc47c(param_1);
  if (iVar2 == 0) {
    return;
  }
  FUN_0e0bc600(iVar3,DAT_0e0bc504,*DAT_0e0bc500 + -1,*DAT_0e0bc500 + -1 >> 0x1f);
  return;
}

