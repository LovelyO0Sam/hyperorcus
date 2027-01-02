
uint FUN_0e03e478(uint param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  int *piVar4;
  
  iVar1 = DAT_0e03e4d0;
  uVar2 = 0;
  param_2 = DAT_0e03e4cc + param_2;
  for (piVar4 = DAT_0e03e4d4; piVar4 != (int *)(param_2 * 4); piVar4 = piVar4 + 1) {
    uVar3 = 1 << ((uint)((int)piVar4 + iVar1) >> 2 & 0xff);
    if (((param_1 & uVar3) != 0) && (*piVar4 != 0)) {
      *piVar4 = 0;
      uVar2 = uVar2 | uVar3;
    }
  }
  if (*(int *)(DAT_0e03e4d8 + 0x14c) != 0) {
    *(undefined4 *)(DAT_0e03e4d8 + 0x14c) = 0;
    uVar2 = uVar2 | 0x80000;
  }
  return uVar2;
}

