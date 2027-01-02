
void FUN_0e07e528(undefined4 param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  
  bVar1 = *(byte *)(DAT_0e07e564 + 0x10);
  iVar3 = DAT_0e07e568 + (uint)bVar1 * 0x18;
  FUN_0e085c28(iVar3);
  *(undefined1 *)(DAT_0e07e56c + (uint)bVar1) = 0;
  iVar2 = FUN_0e07e4ec(param_1);
  if (iVar2 == 0) {
    return;
  }
  FUN_0e07e670(iVar3,DAT_0e07e574,*DAT_0e07e570 + -1,*DAT_0e07e570 + -1 >> 0x1f);
  return;
}

