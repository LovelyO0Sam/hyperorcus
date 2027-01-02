
undefined4 FUN_0e0c5b18(int param_1,undefined1 *param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  byte bVar3;
  int iVar4;
  int iVar5;
  bool bVar6;
  
  iVar1 = DAT_0e0c5b88;
  if (((param_2 != (undefined1 *)0x0) && (param_3 != 0)) && (param_4 != 0)) {
    iVar4 = param_1 * 0x280;
    iVar5 = DAT_0e0c5b88 + iVar4;
    if (*(char *)(DAT_0e0c5b88 + iVar4) == '\0') {
      iVar2 = (uint)*(byte *)(iVar5 + 2) * 0x19 + iVar4 + 0xd + DAT_0e0c5b88;
      *(undefined1 *)((uint)*(byte *)(iVar5 + 2) * 0x19 + iVar4 + DAT_0e0c5b88 + 0xc) = *param_2;
      thunk_FUN_0e0c27fa(iVar2);
      bVar3 = *(char *)(iVar5 + 2) + 1;
      if (*(byte *)(iVar5 + 4) <= bVar3) {
        bVar3 = 0;
      }
      *(byte *)(iVar5 + 2) = bVar3;
      bVar6 = *(byte *)(iVar5 + 3) == bVar3;
      if (bVar6) {
        bVar3 = 1;
      }
      if (bVar6) {
        *(byte *)(iVar1 + iVar4) = bVar3;
      }
      *(undefined1 *)(param_1 * 0x280 + iVar1 + 1) = 0;
      return 1;
    }
  }
  return 0;
}

