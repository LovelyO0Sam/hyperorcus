
void FUN_0e08ac58(int *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  bool bVar6;
  
  uVar4 = (uint)*(byte *)(param_2 + 5);
  uVar1 = (uint)*(byte *)(param_2 + 6);
  iVar5 = *param_1;
  iVar2 = uVar1 * 0xc + DAT_0e08ad44;
  if (*(char *)(iVar2 + 10) != '\0') {
    if (*(char *)(iVar2 + 1) == '\0') {
      *(int *)(iVar5 + 0x358) = 1 << uVar4;
      return;
    }
    return;
  }
  uVar3 = (*(uint *)(iVar5 + (uVar4 + 0x144) * 4) & 0x3ffff) >> 0x10;
  *(int *)(iVar5 + 0x358) = 1 << uVar4;
  if (uVar3 == 1) {
    iVar2 = FUN_0e08a828(uVar1,0,1,1,param_4);
    if (iVar2 != 0) {
      if (iVar2 == 1) {
        iVar2 = *param_1 + uVar4 * 4;
        uVar1 = *(uint *)(iVar2 + 0x510) & 0xfffcffff;
LAB_0e08acde:
        *(uint *)(iVar2 + 0x510) = uVar1;
        return;
      }
      bVar6 = iVar2 == 5;
LAB_0e08ace6:
      if (!bVar6) {
        return;
      }
      goto LAB_0e08acc4;
    }
    iVar2 = *param_1 + uVar4 * 4;
    *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) & 0xfffcffff;
    iVar2 = *param_1 + uVar4 * 4;
    uVar1 = *(uint *)(iVar2 + 0x510) | 0x20000;
  }
  else {
    if (uVar3 != 2) {
      return;
    }
    iVar2 = FUN_0e08a828(uVar1,1,1,2,param_4);
    if (iVar2 != 0) {
      if (iVar2 == 2) {
        iVar2 = *param_1 + uVar4 * 4;
        *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) & 0xfffcffff;
        iVar2 = *param_1 + uVar4 * 4;
        uVar1 = *(uint *)(iVar2 + 0x510) | 0x30000;
        goto LAB_0e08acde;
      }
      bVar6 = iVar2 == 4;
      goto LAB_0e08ace6;
    }
    iVar2 = *param_1 + uVar4 * 4;
    *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) & 0xfffcffff;
    iVar2 = *param_1 + uVar4 * 4;
    uVar1 = *(uint *)(iVar2 + 0x510) | 0x10000;
  }
  *(uint *)(iVar2 + 0x510) = uVar1;
LAB_0e08acc4:
  *(int *)(*param_1 + 0x354) = 1 << uVar4;
  return;
}

