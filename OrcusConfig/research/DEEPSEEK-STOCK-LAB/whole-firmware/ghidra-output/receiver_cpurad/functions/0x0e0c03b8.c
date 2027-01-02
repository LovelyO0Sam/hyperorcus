
undefined4 FUN_0e0c03b8(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  iVar3 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  uVar1 = FUN_0e0bfa0c(param_1,0,param_3,*(int *)(param_1 + 0x10),param_4);
  iVar2 = thunk_FUN_0e0b71d8(param_1,0,param_2);
  if (iVar2 == 0) {
    uVar1 = 0xfffffff4;
  }
  else {
    thunk_FUN_0e0c2154(uVar1,iVar2);
    FUN_0e0c0344(iVar3 + 0xa8,0x10);
    thunk_FUN_0e0c279a(iVar3 + 0x90,2);
    uVar1 = 0;
  }
  return uVar1;
}

