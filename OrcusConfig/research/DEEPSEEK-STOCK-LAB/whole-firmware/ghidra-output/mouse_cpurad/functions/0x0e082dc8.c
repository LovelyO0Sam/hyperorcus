
void FUN_0e082dc8(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 0x10);
  *(byte *)(param_2 + 0x19) = *(byte *)(param_2 + 0x19) | 2;
  FUN_0e0813c0(*(undefined4 *)(iVar3 + 0xa8));
  iVar1 = FUN_0e077864(param_1,0x80,0);
  if (iVar1 == 0) {
    uVar2 = 0xfffffff4;
  }
  else {
    FUN_0e0813c0(param_2,iVar1);
    uVar2 = 0;
    *(byte *)(iVar1 + 0x19) = *(byte *)(iVar1 + 0x19) | 4;
  }
  FUN_0e082914(param_1,*(undefined4 *)(iVar3 + 0xa8),uVar2,param_4);
  return;
}

