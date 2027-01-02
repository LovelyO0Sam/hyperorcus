
undefined4 FUN_0e083290(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  iVar3 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  uVar1 = FUN_0e0828ba(param_1,0,param_3,*(int *)(param_1 + 0x10),param_4);
  iVar2 = thunk_FUN_0e07788c(param_1,0,param_2);
  if (iVar2 == 0) {
    uVar1 = 0xfffffff4;
  }
  else {
    thunk_FUN_0e08583c(uVar1,iVar2);
    FUN_0e08321c(iVar3 + 0xa8,0x10);
    thunk_FUN_0e085ea8(iVar3 + 0x90,2);
    uVar1 = 0;
  }
  return uVar1;
}

