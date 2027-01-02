
bool FUN_0e04233e(int param_1,uint param_2,uint param_3)

{
  if (((int)param_2 < 0) || (*(uint *)(param_1 + 8) <= param_2)) {
    return false;
  }
  return param_3 <= *(uint *)(param_1 + 8) - param_2;
}

