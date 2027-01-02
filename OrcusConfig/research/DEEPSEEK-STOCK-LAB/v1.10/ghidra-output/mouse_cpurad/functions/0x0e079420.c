
int FUN_0e079420(int param_1,uint *param_2)

{
  int iVar1;
  ushort uVar2;
  
  if (*param_2 <= **(uint **)(param_1 + 4)) {
    iVar1 = 0;
    if (((ushort)param_2[1] & 0x7fff) == 1) {
      uVar2 = *(ushort *)(*(int *)(param_1 + 0x10) + 0x108);
    }
    else {
      uVar2 = (ushort)param_2[1] & 0x7fff;
    }
    for (; iVar1 < (int)(uint)*(byte *)(*(int *)(param_1 + 0x10) + 0x10a); iVar1 = iVar1 + 1) {
      if (((uVar2 == 0) || ((*(ushort *)(DAT_0e079478 + iVar1 * 4) & 0x7fff) <= uVar2)) &&
         (*(byte *)((int)param_2 + 5) >> 7 <= *(byte *)(DAT_0e079478 + iVar1 * 4 + 1) >> 7)) {
        return iVar1;
      }
    }
  }
  return -0x16;
}

