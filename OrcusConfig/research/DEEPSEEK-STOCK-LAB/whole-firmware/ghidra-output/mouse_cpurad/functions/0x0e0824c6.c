
undefined4 FUN_0e0824c6(int param_1)

{
  undefined1 uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  
  piVar3 = *(int **)(*(int *)(param_1 + 0x10) + 4);
  iVar4 = *piVar3;
  if (((piVar3[4] != 0) && (*(char *)(iVar4 + 8) == '\0')) &&
     (iVar2 = FUN_0e0818b2(*(undefined4 *)(param_1 + 4)), iVar2 == 0)) {
    uVar1 = FUN_0e0819cc(piVar3[4]);
    *(undefined1 *)(iVar4 + 8) = uVar1;
  }
  return 0;
}

