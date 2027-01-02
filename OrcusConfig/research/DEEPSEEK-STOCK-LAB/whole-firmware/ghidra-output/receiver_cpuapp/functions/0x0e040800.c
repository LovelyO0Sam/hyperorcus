
void FUN_0e040800(undefined4 param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  
  bVar1 = *(byte *)(DAT_0e04083c + 0x10);
  iVar3 = DAT_0e040840 + (uint)bVar1 * 0x18;
  FUN_0e042e64(iVar3);
  *(undefined1 *)(DAT_0e040844 + (uint)bVar1) = 0;
  iVar2 = FUN_0e0407c4(param_1);
  if (iVar2 == 0) {
    return;
  }
  FUN_0e040944(iVar3,DAT_0e04084c,*DAT_0e040848 + -1,*DAT_0e040848 + -1 >> 0x1f);
  return;
}

