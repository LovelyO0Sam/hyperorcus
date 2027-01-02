
undefined4 FUN_0e082ac0(int param_1,uint param_2)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 8);
  if ((param_2 & 0x7f) == 0) {
    uVar2 = 0xffffffea;
  }
  else {
    (**(code **)(iVar3 + 0x3c))();
    iVar1 = FUN_0e082808(*(undefined4 *)(param_1 + 0x10));
    if (iVar1 == 0) {
      uVar2 = 0xffffffff;
    }
    else {
      uVar2 = FUN_0e082a82(param_1,param_2);
    }
    (**(code **)(iVar3 + 0x40))(param_1);
  }
  return uVar2;
}

