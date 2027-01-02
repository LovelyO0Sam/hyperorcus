
void FUN_0e085364(int param_1,int param_2,uint param_3)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  
  iVar2 = *(int *)(param_1 + 0xc);
  uVar4 = *(int *)(param_1 + 8) - iVar2;
  iVar1 = *(int *)(param_1 + 4) + iVar2;
  uVar3 = iVar2 + param_3;
  if (uVar4 <= param_3) {
    param_3 = (iVar2 + param_3) - *(int *)(param_1 + 8);
    FUN_0e088668(iVar1,param_2,uVar4);
    iVar1 = *(int *)(param_1 + 4);
    param_2 = param_2 + uVar4;
    uVar3 = param_3;
  }
  FUN_0e088668(iVar1,param_2,param_3);
  DataMemoryBarrier(0x1f);
  *(uint *)(param_1 + 0xc) = uVar3;
  return;
}

