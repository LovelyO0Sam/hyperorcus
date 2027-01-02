
undefined4 FUN_0e085802(int param_1,uint param_2,uint param_3)

{
  if ((param_3 == 0) || (param_3 < param_2)) {
    return 0xffffffea;
  }
  *(uint *)(param_1 + 8) = param_2;
  *(uint *)(param_1 + 0xc) = param_3;
  *(int *)param_1 = param_1;
  *(int *)(param_1 + 4) = param_1;
  return 0;
}

