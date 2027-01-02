
void FUN_0e0b4064(int param_1,int param_2)

{
  if (param_1 == 0xf) {
    if (param_2 - 0xbU < 0x10) {
      param_2 = param_2 * 5 + 0x92e;
    }
    else {
      param_2 = 0x965;
    }
  }
  else {
    param_2 = param_2 + 0x960;
  }
  *(int *)(DAT_0e0b4090 + 0x708) = param_2 + -0x960;
  return;
}

