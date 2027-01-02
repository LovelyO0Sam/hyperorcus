
undefined4 FUN_0e0425ea(int param_1,uint param_2)

{
  uint *puVar1;
  
  puVar1 = *(uint **)(*(int *)(param_1 + 4) + 4);
  puVar1[1] = param_2 & ~*puVar1;
  puVar1[2] = *puVar1 & param_2;
  return 0;
}

