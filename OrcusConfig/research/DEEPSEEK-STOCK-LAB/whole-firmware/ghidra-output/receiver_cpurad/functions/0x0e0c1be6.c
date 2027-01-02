
uint FUN_0e0c1be6(int param_1,uint param_2,uint param_3)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  
  uVar1 = 0;
  for (uVar3 = 0; uVar3 != param_3; uVar3 = uVar3 + 1) {
    iVar4 = (uVar3 & 0xff) * 4 + 0x100;
    uVar2 = 1 << (uVar3 & 0xff);
    if (((param_2 & uVar2) != 0) && (*(int *)(param_1 + iVar4) != 0)) {
      *(undefined4 *)(param_1 + iVar4) = 0;
      uVar1 = uVar1 | uVar2;
    }
  }
  if (((int)(param_2 << 10) < 0) && (*(int *)(param_1 + 0x154) != 0)) {
    *(undefined4 *)(param_1 + 0x154) = 0;
    uVar1 = uVar1 | 0x200000;
  }
  return uVar1;
}

