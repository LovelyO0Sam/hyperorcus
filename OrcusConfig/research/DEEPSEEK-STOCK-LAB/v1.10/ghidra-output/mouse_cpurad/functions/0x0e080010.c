
void FUN_0e080010(int param_1,uint param_2)

{
  if (param_1 != 0) {
    if (799 < param_2) {
      param_2 = 800;
    }
    if (param_2 < 10) {
      param_2 = 10;
    }
    *(short *)(param_1 + 0x3e) = (short)param_2;
  }
  return;
}

