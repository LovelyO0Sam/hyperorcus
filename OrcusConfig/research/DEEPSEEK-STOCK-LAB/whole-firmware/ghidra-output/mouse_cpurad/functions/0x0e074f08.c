
uint FUN_0e074f08(int param_1,uint param_2)

{
  if (param_1 == 2) {
    if ((param_2 == 1) || (param_2 == 0xff)) {
      param_2 = 0;
    }
    else if (param_2 != 2) {
      return 0;
    }
  }
  else {
    if (param_1 != 4) {
      return 0;
    }
    if ((param_2 - 1 & 0xff) < 0xfe) {
      return 0;
    }
    param_2 = 1;
  }
  if (*(int *)(DAT_0e074f4c + param_2 * 4) == 0) {
    return *DAT_0e074f50 >> (param_2 & 0xff) & 1;
  }
  return 0;
}

