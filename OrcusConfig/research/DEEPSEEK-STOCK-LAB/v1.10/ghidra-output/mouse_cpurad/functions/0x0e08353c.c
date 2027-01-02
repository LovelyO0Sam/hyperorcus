
void FUN_0e08353c(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  iVar1 = thunk_FUN_0e085866(param_2);
  if (iVar1 == 0) {
    return;
  }
  if (*(char *)(param_2 + 0x18) < '\0') {
    if ((*(char *)(param_2 + 0x18) == -0x80) && (iVar2 = FUN_0e082f42(param_1), iVar2 != 0)) {
      *(byte *)(iVar4 + 0x36b) = *(byte *)(iVar4 + 0x36b) | 2;
    }
    iVar1 = FUN_0e077964(param_1,param_2,iVar1);
    if (iVar1 != 0) {
      uVar3 = FUN_0e08290a(param_2);
      FUN_0e082980(param_1,uVar3,0xffffff91,param_4);
      return;
    }
  }
  else {
    FUN_0e077bd0(param_1,iVar1,param_2);
  }
  FUN_0e0828d4(param_2,1);
  return;
}

