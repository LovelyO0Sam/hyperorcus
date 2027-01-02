
int FUN_0e0bf842(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined1 uVar5;
  int iVar6;
  int iVar7;
  undefined8 uVar8;
  
  iVar7 = *(int *)(param_1 + 4);
  iVar3 = *(int *)(param_1 + 0x10);
  iVar4 = *(int *)(iVar3 + 4);
  iVar2 = *(int *)(iVar7 + 4);
  if (*(int *)(iVar3 + 0x10) << 0x1f < 0) {
    iVar6 = **(int **)(*(int *)(iVar2 + 0x10) + 4);
    iVar1 = FUN_0e0be7f0(*(undefined4 *)(iVar2 + 4));
    if (iVar1 == 1) {
      uVar5 = *(undefined1 *)(iVar6 + 0x1b);
    }
    else {
      uVar5 = *(undefined1 *)(iVar6 + 0x14);
    }
    iVar7 = FUN_0e0be668(*(undefined4 *)(iVar7 + 0xc),param_3,param_2,0,0,0);
    if (iVar7 == 0) {
      iVar2 = -0xc;
    }
    else {
      *(undefined1 *)(iVar7 + 0x18) = uVar5;
      uVar8 = FUN_0e0bf584(iVar2,iVar7);
      iVar2 = (int)uVar8;
      if (iVar2 == 0) {
        if (*(int *)(iVar4 + 0x18) == 0) {
          FUN_0e0bb748(iVar3 + 0x14,(int)((ulonglong)uVar8 >> 0x20),0xffffffff,0xffffffff);
        }
      }
      else {
        FUN_0e0b5e40(iVar7);
      }
    }
  }
  else {
    iVar2 = -0xd;
  }
  return iVar2;
}

