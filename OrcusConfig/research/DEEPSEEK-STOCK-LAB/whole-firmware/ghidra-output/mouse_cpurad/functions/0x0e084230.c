
int FUN_0e084230(int param_1,uint *param_2)

{
  uint uVar1;
  int iVar2;
  
  if ((short)param_2[1] == 0) {
    uVar1 = *param_2;
    iVar2 = 0;
    if (uVar1 == 0xffffffff) {
      uVar1 = *(uint *)(param_1 + 0xc);
    }
    do {
      if (uVar1 <= *(uint *)(param_1 + iVar2 * 4)) {
        return iVar2;
      }
      iVar2 = iVar2 + 1;
    } while (iVar2 != 4);
  }
  return -0x16;
}

