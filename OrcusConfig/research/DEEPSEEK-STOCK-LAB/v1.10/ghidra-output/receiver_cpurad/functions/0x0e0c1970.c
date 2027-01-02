
undefined4 FUN_0e0c1970(int param_1,uint param_2,uint param_3)

{
  int iVar1;
  
  iVar1 = *(int *)(*(int *)(param_1 + 4) + 4);
  *(uint *)(iVar1 + 4) = param_3 & param_2;
  *(uint *)(iVar1 + 8) = param_2 & ~param_3;
  return 0;
}

