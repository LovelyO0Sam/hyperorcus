
int FUN_0e0bfd0a(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 extraout_r2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 8);
  (**(code **)(iVar3 + 0x3c))();
  iVar1 = FUN_0e0bf9d2(*(undefined4 *)(param_1 + 0x10));
  if (iVar1 == 0) {
    iVar1 = -1;
  }
  else {
    iVar2 = FUN_0e0bfa0c(param_1,param_2);
    if ((iVar2 == 0) || (-1 < (int)((uint)*(byte *)(iVar2 + 0x14) << 0x1f))) {
      iVar1 = -0x13;
    }
    else if ((*(byte *)(iVar2 + 0x19) & 3) == 1) {
      iVar1 = -0x86;
    }
    else {
      iVar1 = (**(code **)(iVar3 + 0x10))
                        (param_1,iVar2,extraout_r2,*(code **)(iVar3 + 0x10),param_4);
      if (iVar1 == 0) {
        *(byte *)(iVar2 + 0x14) = *(byte *)(iVar2 + 0x14) & 0xfd;
      }
    }
  }
  (**(code **)(iVar3 + 0x40))(param_1);
  return iVar1;
}

