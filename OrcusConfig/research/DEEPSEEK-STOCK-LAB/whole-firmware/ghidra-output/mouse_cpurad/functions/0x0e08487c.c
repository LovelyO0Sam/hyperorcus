
void FUN_0e08487c(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar2 = *(int *)(*(int *)(param_1 + 4) + 4);
  iVar1 = FUN_0e07512c();
  if (iVar1 < 0) {
    return;
  }
  *(undefined4 *)(iVar2 + 4) = param_2;
  FUN_0e07501c(param_1);
  return;
}

