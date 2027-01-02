
void FUN_0e0be68e(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  
  if (*(int *)(param_1 + 4) != 0) {
    iVar2 = param_2;
    do {
      iVar1 = iVar2;
      iVar2 = *(int *)(iVar1 + 4);
    } while (iVar2 != 0);
    *(int *)(iVar1 + 4) = *(int *)(param_1 + 4);
  }
  *(int *)(param_1 + 4) = param_2;
  return;
}

