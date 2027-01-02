
void FUN_0e07e560(undefined4 param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  
  bVar1 = *(byte *)(DAT_0e07e59c + 0x10);
  iVar3 = DAT_0e07e5a0 + (uint)bVar1 * 0x18;
  FUN_0e085c94(iVar3);
  *(undefined1 *)(DAT_0e07e5a4 + (uint)bVar1) = 0;
  iVar2 = FUN_0e07e524(param_1);
  if (iVar2 == 0) {
    return;
  }
  FUN_0e07e6a8(iVar3,DAT_0e07e5ac,*DAT_0e07e5a8 + -1,*DAT_0e07e5a8 + -1 >> 0x1f);
  return;
}

