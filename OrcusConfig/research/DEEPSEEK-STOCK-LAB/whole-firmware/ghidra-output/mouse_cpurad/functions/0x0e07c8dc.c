
uint * FUN_0e07c8dc(uint param_1)

{
  uint *puVar1;
  int iVar2;
  uint *puVar3;
  
  if ((param_1 & 0xfffffff) >> 0x18 == 0xf) {
    iVar2 = 3;
    puVar1 = DAT_0e07c920;
  }
  else {
    iVar2 = 1;
    puVar1 = DAT_0e07c91c;
  }
  puVar3 = puVar1 + iVar2 * 6;
  do {
    if ((*puVar1 & -puVar1[5] & 0xffffff) >> 0x10 == (-puVar1[5] & param_1 & 0xffffff) >> 0x10) {
      return puVar1;
    }
    puVar1 = puVar1 + 6;
  } while (puVar3 != puVar1);
  return (uint *)0x0;
}

