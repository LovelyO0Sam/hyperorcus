
int FUN_0e0bddaa(int *param_1,int param_2,int param_3,int param_4)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  
  iVar5 = *param_1;
  uVar1 = *(uint *)(iVar5 + 0x24);
  uVar2 = (param_3 + 3 + uVar1) / uVar1;
  if (param_4 < 0) {
    iVar3 = param_2;
  }
  else {
    uVar4 = (param_4 + 3 + uVar1) / uVar1;
    if (uVar2 < uVar4) {
      return -0x16;
    }
    uVar2 = uVar2 - uVar4;
    *(int *)(*(int *)(iVar5 + 0x20) + param_2 * uVar1) = param_4;
    iVar3 = param_2 + uVar4;
  }
  if (uVar2 != 0) {
    iVar5 = FUN_0e0bd77a(*(undefined4 *)(iVar5 + 0x2c),uVar2,iVar3,param_4,param_4);
    if (iVar5 < 0) {
      return iVar5;
    }
    FUN_0e0bb6e0(param_1 + 0x1a);
  }
  return param_2;
}

