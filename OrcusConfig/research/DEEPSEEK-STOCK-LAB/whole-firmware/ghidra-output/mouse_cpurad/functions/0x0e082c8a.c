
int FUN_0e082c8a(int param_1)

{
  int iVar1;
  int iVar2;
  uint *puVar3;
  int iVar4;
  
  iVar4 = *(int *)(param_1 + 8);
  iVar2 = *(int *)(param_1 + 0x10);
  (**(code **)(iVar4 + 0x3c))();
  iVar1 = FUN_0e082808(*(undefined4 *)(param_1 + 0x10));
  if (iVar1 == 0) {
    iVar1 = -1;
  }
  else {
    iVar1 = FUN_0e082814(*(undefined4 *)(param_1 + 0x10));
    if (iVar1 == 0) {
      *(undefined4 *)(iVar2 + 0xa4) = 0;
      iVar1 = (**(code **)(iVar4 + 0x2c))(param_1);
      if (iVar1 == 0) {
        puVar3 = (uint *)(iVar2 + 0xa0);
        *puVar3 = *puVar3 | 2;
      }
    }
    else {
      iVar1 = -0x78;
    }
  }
  (**(code **)(iVar4 + 0x40))(param_1);
  return iVar1;
}

