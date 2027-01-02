
undefined4 FUN_0e0bfcb6(int param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 8);
  (**(code **)(iVar3 + 0x3c))();
  iVar1 = FUN_0e0bf9d2(*(undefined4 *)(param_1 + 0x10));
  if (iVar1 == 0) {
    uVar2 = 0xffffffff;
  }
  else {
    iVar1 = FUN_0e0bfa0c(param_1,param_2);
    if ((iVar1 == 0) || (-1 < (int)((uint)*(byte *)(iVar1 + 0x14) << 0x1f))) {
      uVar2 = 0xffffffed;
    }
    else if ((*(byte *)(iVar1 + 0x19) & 3) == 1) {
      uVar2 = 0xffffff7a;
    }
    else {
      uVar2 = (**(code **)(iVar3 + 0xc))(param_1,iVar1);
    }
  }
  (**(code **)(iVar3 + 0x40))(param_1);
  return uVar2;
}

