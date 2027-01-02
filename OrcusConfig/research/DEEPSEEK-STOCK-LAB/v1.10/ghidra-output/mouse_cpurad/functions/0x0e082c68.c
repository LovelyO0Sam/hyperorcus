
undefined4 FUN_0e082c68(int param_1,undefined4 param_2)

{
  int iVar1;
  int *piVar2;
  undefined4 uVar3;
  int iVar4;
  
  iVar4 = *(int *)(param_1 + 8);
  (**(code **)(iVar4 + 0x3c))();
  iVar1 = FUN_0e082874(*(undefined4 *)(param_1 + 0x10));
  if (iVar1 == 0) {
    uVar3 = 0xffffffff;
  }
  else {
    piVar2 = (int *)FUN_0e0828ba(param_1,param_2);
    if (piVar2 == (int *)0x0) {
      uVar3 = 0xffffffed;
    }
    else {
      uVar3 = 0;
      if (*piVar2 != 0) {
        uVar3 = (**(code **)(iVar4 + 8))(param_1,piVar2);
      }
    }
  }
  (**(code **)(iVar4 + 0x40))(param_1);
  return uVar3;
}

