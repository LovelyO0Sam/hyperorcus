
void FUN_0e082610(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 extraout_r1;
  undefined4 *puVar2;
  undefined4 *extraout_r2;
  int iVar3;
  int iVar4;
  
  iVar3 = *(int *)(*(int *)(param_1 + 0x10) + 0x10);
  puVar2 = *(undefined4 **)(iVar3 + 4);
  iVar4 = **(int **)(*(int *)(param_1 + 0x10) + 4);
  *(uint *)(iVar3 + 0x10) = *(uint *)(iVar3 + 0x10) | 1;
  uVar1 = 1;
  *(undefined1 *)(iVar3 + 0x35) = 1;
  if ((code *)*puVar2 != (code *)0x0) {
    (*(code *)*puVar2)();
    uVar1 = extraout_r1;
    puVar2 = extraout_r2;
  }
  if (*(char *)(iVar4 + 0x20) == '\0') {
    return;
  }
  FUN_0e07dab4(iVar3 + 0x24,uVar1,puVar2,param_4);
  return;
}

