
undefined4 FUN_0e0c1a44(int param_1,uint param_2,int param_3)

{
  if (0x1f < param_2) {
    return 0xffffffea;
  }
  if (param_3 == 0) {
    *(undefined4 *)(**(int **)(param_1 + 4) + (param_2 & 0x3f) * 4) = 1;
    return 0;
  }
  return 0xffffff86;
}

