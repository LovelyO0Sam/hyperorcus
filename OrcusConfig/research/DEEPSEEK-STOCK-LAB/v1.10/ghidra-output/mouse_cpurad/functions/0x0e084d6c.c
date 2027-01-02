
undefined4 FUN_0e084d6c(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  uint uVar6;
  
  if (param_2 == 1) {
    FUN_0e084d4e(*(undefined4 *)(*(int *)(param_1 + 4) + 0xc),0,param_3,*(int *)(param_1 + 4),
                 param_4);
    piVar4 = *(int **)(param_1 + 4);
    iVar2 = *piVar4;
    FUN_0e084d4e(piVar4[3],0);
    *(undefined4 *)(iVar2 + 0x500) = 8;
    if ((char)piVar4[2] == '\0') {
      *(int *)(iVar2 + 0x704) = piVar4[10];
      *(undefined4 *)(iVar2 + 0x708) = 1;
      *(undefined4 *)(iVar2 + 0x14c) = 0;
      *(undefined4 *)(iVar2 + 0x28) = 1;
    }
  }
  else {
    if (param_2 != 0) {
      return 0xffffff7a;
    }
    piVar4 = *(int **)(param_1 + 4);
    iVar2 = *piVar4;
    if (*(int *)(iVar2 + 0x150) != 0) {
      *(undefined4 *)(iVar2 + 0x2c) = 1;
      do {
      } while (*(int *)(iVar2 + 0x124) == 0);
      *(undefined4 *)(iVar2 + 0x150) = 0;
      *(undefined4 *)(iVar2 + 0x124) = 0;
      *(undefined4 *)(iVar2 + 0x14c) = 0;
      *(undefined4 *)(iVar2 + 0x114) = 0;
    }
    iVar3 = **(int **)(param_1 + 4);
    uVar6 = (*(int **)(param_1 + 4))[1] & 1;
    if (uVar6 == 0) {
      iVar5 = 1000;
      *(undefined4 *)(iVar3 + 0x308) = 0x4000000;
      do {
        iVar1 = FUN_0e084cb4(*(undefined4 *)(param_1 + 4));
        if (iVar1 != 0) break;
        thunk_FUN_0e085400(1);
        iVar5 = iVar5 + -1;
      } while (iVar5 != 0);
      if (*(int *)(iVar3 + 0x130) == 0) {
        *(undefined4 *)(iVar3 + 0x168) = 0;
        *(undefined4 *)(iVar3 + 0x54) = 1;
      }
    }
    iVar5 = 1000;
    do {
      if (*(int *)(iVar3 + 0x130) != 0) break;
      thunk_FUN_0e085400(1);
      iVar5 = iVar5 + -1;
    } while (iVar5 != 0);
    if (uVar6 == 0) {
      *(undefined4 *)(iVar3 + 0x304) = 0x4000000;
    }
    FUN_0e084d4e(piVar4[3],1);
    *(undefined4 *)(iVar2 + 0x500) = 0;
  }
  return 0;
}

