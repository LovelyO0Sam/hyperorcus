
int FUN_0e075e74(int param_1,int *param_2)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar2 = *(int *)((uint)*(byte *)(param_1 + 10) * 0x24 + DAT_0e075e94 + 0x1c);
  piVar1 = *(int **)(iVar2 + 4);
  iVar3 = *(int *)(iVar2 + 8);
  *param_2 = iVar3;
  iVar4 = *piVar1;
  iVar2 = FUN_0e075e54();
  return iVar3 * iVar2 + iVar4;
}

