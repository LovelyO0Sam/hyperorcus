
void FUN_0e08aa98(int *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  
  uVar3 = (uint)*(byte *)(param_2 + 5);
  iVar4 = *param_1;
  iVar1 = (uint)*(byte *)(param_2 + 6) * 0xc + DAT_0e08ab64;
  if (*(char *)(iVar1 + 10) != '\0') {
    if (*(char *)(iVar1 + 1) == '\0') {
      *(int *)(iVar4 + 0x358) = 1 << uVar3;
      return;
    }
    return;
  }
  uVar2 = (*(uint *)(iVar4 + (uVar3 + 0x144) * 4) & 0x3ffff) >> 0x10;
  *(int *)(iVar4 + 0x358) = 1 << uVar3;
  if (uVar2 == 2) {
    iVar1 = FUN_0e08a738(*(undefined1 *)(param_2 + 6),0,2,param_2,param_4);
    if (iVar1 != 0) {
      if (iVar1 == 1) {
        iVar1 = *param_1 + uVar3 * 4;
        *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) & 0xfffcffff;
        return;
      }
      if (iVar1 != 5) {
        return;
      }
LAB_0e08ab20:
      iVar1 = *param_1 + uVar3 * 4;
      *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) & 0xfffcffff;
      iVar1 = *param_1 + uVar3 * 4;
      uVar2 = *(uint *)(iVar1 + 0x510) | 0x20000;
      goto LAB_0e08ab40;
    }
  }
  else {
    if (uVar2 != 1) {
      return;
    }
    iVar1 = FUN_0e08a738(*(undefined1 *)(param_2 + 6),1,1,param_2,param_4);
    if (iVar1 == 0) goto LAB_0e08ab20;
    if (iVar1 != 4) {
      return;
    }
  }
  iVar1 = *param_1 + uVar3 * 4;
  *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) & 0xfffcffff;
  iVar1 = *param_1 + uVar3 * 4;
  uVar2 = *(uint *)(iVar1 + 0x510) | 0x10000;
LAB_0e08ab40:
  *(uint *)(iVar1 + 0x510) = uVar2;
  *(int *)(*param_1 + 0x354) = 1 << uVar3;
  return;
}

