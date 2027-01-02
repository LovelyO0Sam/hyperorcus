
void FUN_0e07ffee(int param_1,int param_2,int param_3)

{
  if (param_1 != 0) {
    if (param_2 == 0) {
      param_2 = 1;
    }
    if (param_3 == 0) {
      param_3 = 1;
    }
    *(short *)(param_1 + 0x40) = (short)param_2;
    *(short *)(param_1 + 0x42) = (short)param_3;
  }
  return;
}

