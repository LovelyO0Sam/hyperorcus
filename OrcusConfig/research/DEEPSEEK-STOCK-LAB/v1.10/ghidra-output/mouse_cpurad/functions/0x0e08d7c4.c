
undefined1 FUN_0e08d7c4(int param_1,int param_2,int param_3)

{
  int iVar1;
  undefined1 uVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  bool bVar7;
  
  iVar1 = DAT_0e08d828;
  iVar5 = param_1 * 0x142;
  iVar6 = DAT_0e08d828 + iVar5;
  if (*(char *)(DAT_0e08d828 + iVar5) == '\0') {
    uVar2 = 0;
    if ((param_2 != 0) && (param_3 != 0)) {
      iVar3 = (short)(ushort)*(byte *)(iVar6 + 2) * 0xd + iVar5 + 0xb + DAT_0e08d828;
      *(char *)((uint)*(byte *)(iVar6 + 2) * 0xd + iVar5 + DAT_0e08d828 + 10) = (char)param_3;
      thunk_FUN_0e088668(iVar3);
      uVar4 = *(byte *)(iVar6 + 2) + 1;
      uVar4 = uVar4 - (uint)*(byte *)(iVar6 + 4) * (uVar4 / *(byte *)(iVar6 + 4));
      uVar2 = (undefined1)uVar4;
      bVar7 = (uint)*(byte *)(iVar6 + 3) == (uVar4 & 0xff);
      *(undefined1 *)(iVar6 + 2) = uVar2;
      if (bVar7) {
        uVar2 = 1;
      }
      if (bVar7) {
        *(undefined1 *)(iVar1 + iVar5) = uVar2;
      }
      uVar2 = 1;
      *(undefined1 *)(param_1 * 0x142 + iVar1 + 1) = 0;
    }
  }
  else {
    uVar2 = 0;
  }
  return uVar2;
}

