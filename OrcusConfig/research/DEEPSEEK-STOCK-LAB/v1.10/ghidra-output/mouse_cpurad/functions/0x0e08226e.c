
int FUN_0e08226e(undefined4 param_1,undefined4 param_2,int param_3)

{
  undefined1 uVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  
  uVar3 = 0;
  iVar4 = *(int *)(param_3 + 4);
  uVar1 = *(undefined1 *)(iVar4 + 5);
  uVar5 = param_1;
  uVar6 = param_2;
  while( true ) {
    if ((int)(uint)*(byte *)(iVar4 + 4) <= (int)uVar3) {
      return 0;
    }
    iVar2 = FUN_0e08202c(param_1,param_2,uVar1,uVar3 & 0xff,uVar5,uVar6);
    if (iVar2 == 0) break;
    uVar5 = 0;
    iVar2 = FUN_0e082182(param_1,iVar2,1,uVar3 & 0xff);
    if (iVar2 != 0) {
      return iVar2;
    }
    uVar3 = uVar3 + 1;
  }
  return -0x3d;
}

