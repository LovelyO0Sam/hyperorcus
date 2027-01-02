
undefined4 FUN_0e0bde38(int *param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 local_14;
  undefined4 uStack_10;
  
  local_14 = param_2;
  uStack_10 = param_3;
  iVar1 = FUN_0e0bdc7c(*param_1 + 0x20,param_2,&local_14,0,param_1);
  if (iVar1 == 0) {
    return 0xffffffea;
  }
  uVar2 = FUN_0e0bddaa(param_1,param_2,local_14,0xffffffff);
  return uVar2;
}

