
undefined4 FUN_0e0bec00(int param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  
  iVar2 = *(int *)(param_1 + 8);
  if (*(int *)(*(int *)(param_1 + 0x10) + 0xa0) << 0x1e < 0) {
    (**(code **)(iVar2 + 0x3c))();
    uVar1 = (**(code **)(iVar2 + 0x24))(param_1,param_2);
    (**(code **)(iVar2 + 0x40))(param_1);
  }
  else {
    uVar1 = 0xffffffff;
  }
  return uVar1;
}

