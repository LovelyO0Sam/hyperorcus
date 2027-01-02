
undefined4 FUN_23003714(int param_1,int param_2,int param_3)

{
  int iVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  bool bVar5;
  
  iVar1 = DAT_23003770;
  if (param_2 != 0) {
    if (param_3 == 0) {
      return 0;
    }
    iVar4 = param_1 * 0x280;
    iVar3 = DAT_23003770 + iVar4;
    if (*(char *)(DAT_23003770 + iVar4) == '\0') {
      thunk_FUN_0e0c27fa((short)(ushort)*(byte *)(iVar3 + 2) * 0x19 + iVar4 + 0xc + DAT_23003770);
      bVar2 = *(char *)(iVar3 + 2) + 1;
      if (*(byte *)(iVar3 + 4) <= bVar2) {
        bVar2 = 0;
      }
      *(byte *)(iVar3 + 2) = bVar2;
      bVar5 = *(byte *)(iVar3 + 3) == bVar2;
      if (bVar5) {
        bVar2 = 1;
      }
      if (bVar5) {
        *(byte *)(iVar1 + iVar4) = bVar2;
      }
      *(undefined1 *)(param_1 * 0x280 + iVar1 + 1) = 0;
      return 1;
    }
  }
  return 0;
}

