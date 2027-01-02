
uint * FUN_0e0baaa8(uint param_1)

{
  uint *puVar1;
  int iVar2;
  bool bVar3;
  
  bVar3 = (param_1 & 0xfffffff) >> 0x18 != 0xf;
  puVar1 = DAT_0e0bab04;
  if (bVar3) {
    puVar1 = DAT_0e0bab00;
  }
  if (bVar3) {
    iVar2 = 1;
  }
  else {
    iVar2 = 2;
  }
  if ((*puVar1 & -puVar1[5] & 0xffffff) >> 0x10 != (-puVar1[5] & param_1 & 0xffffff) >> 0x10) {
    if ((iVar2 == 2) &&
       ((puVar1[6] & -puVar1[0xb] & 0xffffff) >> 0x10 == (param_1 & -puVar1[0xb] & 0xffffff) >> 0x10
       )) {
      puVar1 = puVar1 + 6;
    }
    else {
      puVar1 = (uint *)0x0;
    }
  }
  return puVar1;
}

