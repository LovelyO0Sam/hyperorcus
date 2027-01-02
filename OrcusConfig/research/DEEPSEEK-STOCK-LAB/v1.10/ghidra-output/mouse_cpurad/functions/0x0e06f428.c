
int FUN_0e06f428(void)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  iVar1 = DAT_0e06f468;
  if ((*(uint *)(DAT_0e06f468 + 8) & 1) == 0) {
    uVar3 = 0;
    do {
      uVar2 = uVar3 + 1;
      uVar3 = uVar2 & 0xffff;
      FUN_0e06e704();
      if (uVar3 == 100) {
        return 0;
      }
    } while (-1 < (int)((*(uint *)(iVar1 + (uVar3 >> 5) * 4 + 8) >> (uVar2 & 0x1f)) << 0x1f));
  }
  else {
    uVar3 = 0;
  }
  return uVar3 * 0x800 + 0x1a9000;
}

