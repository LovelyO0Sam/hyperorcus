
void FUN_0e08489c(int param_1,uint param_2,uint param_3)

{
  int iVar1;
  int iVar2;
  
  iVar2 = *(int *)(*(int *)(param_1 + 4) + 4);
  iVar1 = FUN_0e07512c();
  if (iVar1 < 0) {
    return;
  }
  *(uint *)(iVar2 + 4) = param_3 & param_2;
  *(uint *)(iVar2 + 8) = param_2 & ~(param_3 & param_2);
  FUN_0e07501c(param_1);
  return;
}

