
void FUN_0e06f788(int *param_1)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  iVar1 = DAT_0e06f7c0;
  if (param_1 != (int *)0x0) {
    uVar3 = 0;
    uVar2 = 0;
    do {
      if ((int)((*(uint *)(iVar1 + ((uVar3 & 0xffff) >> 5) * 4 + 8) >> (uVar3 & 0x1f)) << 0x1f) < 0)
      {
        uVar2 = uVar2 + 1 & 0xffff;
      }
      uVar3 = uVar3 + 1;
      FUN_0e06e704();
    } while (uVar3 != 100);
    *param_1 = uVar2 << 0xb;
  }
  return;
}

