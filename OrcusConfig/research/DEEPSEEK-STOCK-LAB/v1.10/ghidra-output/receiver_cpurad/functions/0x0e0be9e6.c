
undefined4 FUN_0e0be9e6(int param_1,int *param_2)

{
  int *piVar1;
  undefined4 uVar2;
  
  FUN_0e0be7de();
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
    uVar2 = 0xffffffff;
  }
  else if ((param_2[4] == 0) && (param_2[3] == 0)) {
    uVar2 = 0xffffffea;
  }
  else {
    if (*(int *)(param_1 + 0x68) == 0) {
      *(int *)(param_1 + 0x68) = param_1 + 0x68;
      *(int *)(param_1 + 0x6c) = param_1 + 0x68;
    }
    if (*param_2 == 0) {
      piVar1 = *(int **)(param_1 + 0x6c);
      *param_2 = param_1 + 0x68;
      param_2[1] = (int)piVar1;
      *piVar1 = (int)param_2;
      *(int **)(param_1 + 0x6c) = param_2;
      uVar2 = 0;
    }
    else {
      uVar2 = 0xffffff88;
    }
  }
  thunk_FUN_0e0bb5dc(param_1 + 4);
  return uVar2;
}

