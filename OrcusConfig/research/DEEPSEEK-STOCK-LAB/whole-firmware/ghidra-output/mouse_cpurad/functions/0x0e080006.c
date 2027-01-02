
void FUN_0e080006(int param_1,int param_2)

{
  if (param_1 != 0) {
    if (param_2 == 0) {
      param_2 = 1;
    }
    *(short *)(param_1 + 0x44) = (short)param_2;
  }
  return;
}

