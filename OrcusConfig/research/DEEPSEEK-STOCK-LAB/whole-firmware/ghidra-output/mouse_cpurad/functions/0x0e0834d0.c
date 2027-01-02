
void FUN_0e0834d0(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  iVar1 = thunk_FUN_0e0857fa(param_2);
  if (iVar1 == 0) {
    return;
  }
  if (*(char *)(param_2 + 0x18) < '\0') {
    if ((*(char *)(param_2 + 0x18) == -0x80) && (iVar2 = FUN_0e082ed6(param_1), iVar2 != 0)) {
      *(byte *)(iVar4 + 0x36b) = *(byte *)(iVar4 + 0x36b) | 2;
    }
    iVar1 = FUN_0e07793c(param_1,param_2,iVar1);
    if (iVar1 != 0) {
      uVar3 = FUN_0e08289e(param_2);
      FUN_0e082914(param_1,uVar3,0xffffff91,param_4);
      return;
    }
  }
  else {
    FUN_0e077ba8(param_1,iVar1,param_2);
  }
  FUN_0e082868(param_2,1);
  return;
}

