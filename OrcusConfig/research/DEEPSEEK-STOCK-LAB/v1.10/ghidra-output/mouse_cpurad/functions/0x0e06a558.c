
void FUN_0e06a558(int param_1)

{
  int *piVar1;
  
  piVar1 = DAT_0e06a590;
  if (param_1 == 1) {
    if (*DAT_0e06a590 != 0) {
      if (*DAT_0e06a594 != 0) {
        thunk_FUN_0e07aa2c(*DAT_0e06a594,*(undefined2 *)(*DAT_0e06a590 + 3));
        FUN_0e069bc0(*(undefined2 *)(*piVar1 + 3));
        return;
      }
    }
  }
  else if (param_1 == 2) {
    FUN_0e069bec();
    return;
  }
  return;
}

