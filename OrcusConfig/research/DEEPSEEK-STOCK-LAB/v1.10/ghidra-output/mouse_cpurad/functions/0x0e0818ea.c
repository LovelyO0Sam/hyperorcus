
undefined4 * FUN_0e0818ea(int param_1,uint param_2,uint param_3)

{
  int *piVar1;
  bool bVar2;
  
  piVar1 = *(int **)(param_1 + 0x50);
  if (piVar1 != (int *)(param_1 + 0x50)) {
    for (; piVar1 != (undefined4 *)0x0; piVar1 = (int *)*piVar1) {
      if (*(byte *)((int)piVar1 + 0x15) == param_2) {
        if (param_2 == 3) {
          bVar2 = *(byte *)(piVar1 + 2) == param_3;
        }
        else {
          bVar2 = param_2 == 0xf;
        }
        if (bVar2) {
          return piVar1;
        }
      }
      if (piVar1 == *(undefined4 **)(param_1 + 0x54)) {
        return (undefined4 *)0x0;
      }
    }
  }
  return (undefined4 *)0x0;
}

