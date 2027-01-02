
void FUN_0e0bf7ee(int param_1)

{
  int iVar1;
  int iVar2;
  undefined1 uVar3;
  int iVar4;
  undefined8 uVar5;
  
  iVar1 = *(int *)(*(int *)(param_1 + -0x24) + 4);
  iVar2 = *(int *)(iVar1 + 4);
  if (*(int *)(param_1 + -0x14) << 0x1f < 0) {
    iVar4 = **(int **)(*(int *)(iVar2 + 0x10) + 4);
    uVar5 = FUN_0e0be7f0(*(undefined4 *)(iVar2 + 4));
    if ((int)uVar5 == 1) {
      uVar3 = *(undefined1 *)(iVar4 + 0x29);
    }
    else {
      uVar3 = *(undefined1 *)(iVar4 + 0x22);
    }
    iVar1 = FUN_0e0be660(*(undefined4 *)(iVar1 + 8),(int)((ulonglong)uVar5 >> 0x20),0,0);
    if (iVar1 != 0) {
      *(undefined1 *)(iVar1 + 0x18) = uVar3;
      iVar2 = FUN_0e0bf584(iVar2,iVar1);
      if (iVar2 != 0) {
        FUN_0e0b5e40(iVar1);
        return;
      }
    }
  }
  return;
}

