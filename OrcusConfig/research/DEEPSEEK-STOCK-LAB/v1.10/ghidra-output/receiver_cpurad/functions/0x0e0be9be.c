
int * FUN_0e0be9be(int param_1,uint param_2)

{
  int *piVar1;
  
  piVar1 = *(int **)(param_1 + 0x68);
  if (piVar1 == (int *)(param_1 + 0x68)) {
LAB_0e0be9ca:
    piVar1 = (int *)0x0;
  }
  else if (piVar1 != (int *)0x0) {
    while (*(byte *)(piVar1 + 2) != param_2) {
      if (*(int **)(param_1 + 0x6c) == piVar1) goto LAB_0e0be9ca;
      piVar1 = (int *)*piVar1;
      if (piVar1 == (int *)0x0) {
        return (int *)0x0;
      }
    }
  }
  return piVar1;
}

