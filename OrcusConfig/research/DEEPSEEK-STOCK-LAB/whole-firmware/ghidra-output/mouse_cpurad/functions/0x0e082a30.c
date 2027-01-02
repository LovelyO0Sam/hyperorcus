
undefined4
FUN_0e082a30(int param_1,uint param_2,undefined4 param_3,undefined4 param_4,undefined1 param_5)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  uint uVar4;
  
  iVar3 = *(int *)(param_1 + 8);
  if ((param_2 & 0x7f) == 0) {
    uVar2 = 0xffffffea;
  }
  else {
    uVar4 = param_2;
    (**(code **)(iVar3 + 0x3c))();
    iVar1 = FUN_0e082814(*(undefined4 *)(param_1 + 0x10));
    if (iVar1 == 0) {
      uVar2 = 0xffffffff;
    }
    else {
      uVar2 = FUN_0e0829cc(param_1,param_2,param_3,param_4,param_5,uVar4);
    }
    (**(code **)(iVar3 + 0x40))(param_1);
  }
  return uVar2;
}

