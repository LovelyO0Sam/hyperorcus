
undefined4 FUN_0e082bac(int param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 8);
  (**(code **)(iVar3 + 0x3c))();
  iVar1 = FUN_0e082814(*(undefined4 *)(param_1 + 0x10));
  if ((iVar1 == 0) || (*(char *)(param_2 + 0x18) == '\0')) {
    uVar2 = 0xffffffff;
  }
  else {
    iVar1 = FUN_0e08284e(param_1);
    if ((iVar1 == 0) || (-1 < (int)((uint)*(byte *)(iVar1 + 0x14) << 0x1f))) {
      uVar2 = 0xffffffed;
    }
    else {
      *(byte *)(param_2 + 0x19) = *(byte *)(param_2 + 0x19) & 0xfe;
      uVar2 = (**(code **)(iVar3 + 4))(param_1,iVar1,param_2);
    }
  }
  (**(code **)(iVar3 + 0x40))(param_1);
  return uVar2;
}

