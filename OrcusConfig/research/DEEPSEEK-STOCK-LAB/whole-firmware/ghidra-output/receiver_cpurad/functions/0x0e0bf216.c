
void FUN_0e0bf216(undefined4 param_1,uint param_2)

{
  int iVar1;
  int *piVar2;
  int *piVar3;
  
  iVar1 = FUN_0e0bef68();
  if (iVar1 != 0) {
    for (piVar2 = *(int **)(iVar1 + 0xc); piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
      piVar3 = *(int **)(piVar2[1] + 0xc);
      if (piVar3 != (int *)0x0) {
        for (iVar1 = 0; iVar1 < (int)(uint)*(byte *)(piVar3 + 1); iVar1 = iVar1 + 1) {
          if (*(byte *)(*piVar3 + iVar1) == param_2) {
            return;
          }
        }
      }
    }
  }
  return;
}

