
undefined4 FUN_0e0bff38(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  uint *puVar3;
  int iVar4;
  int iVar5;
  
  iVar5 = *(int *)(param_1 + 8);
  iVar4 = *(int *)(param_1 + 0x10);
  (**(code **)(iVar5 + 0x3c))();
  iVar1 = FUN_0e0bf9d2(*(undefined4 *)(param_1 + 0x10));
  if (iVar1 == 0) {
    iVar1 = FUN_0e0bf9c6(*(undefined4 *)(param_1 + 0x10));
    if (iVar1 == 0) {
      uVar2 = 0xffffff88;
    }
    else {
      uVar2 = (**(code **)(iVar5 + 0x38))(param_1);
      puVar3 = (uint *)(iVar4 + 0xa0);
      *puVar3 = *puVar3 & 0xfffffffe;
    }
  }
  else {
    uVar2 = 0xfffffff0;
  }
  (**(code **)(iVar5 + 0x40))(param_1);
  return uVar2;
}

