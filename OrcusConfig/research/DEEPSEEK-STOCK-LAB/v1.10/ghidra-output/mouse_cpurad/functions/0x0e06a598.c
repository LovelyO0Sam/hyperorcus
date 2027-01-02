
void FUN_0e06a598(int param_1,undefined4 param_2)

{
  int *piVar1;
  int *piVar2;
  undefined1 *puVar3;
  undefined1 *puVar4;
  undefined4 extraout_r2;
  undefined4 uVar5;
  undefined4 extraout_r2_00;
  int iVar6;
  int *piVar7;
  int iVar8;
  int *piVar9;
  undefined1 auStack_16 [2];
  
  piVar7 = DAT_0e06a674;
  piVar9 = DAT_0e06a670;
  piVar2 = DAT_0e06a65c;
  piVar1 = DAT_0e06a658;
  if (param_1 == 1) {
    iVar6 = *DAT_0e06a658;
    if (iVar6 == 0) {
      return;
    }
    if (*DAT_0e06a65c == 0) {
      return;
    }
    FUN_0e069c48(*(undefined2 *)(iVar6 + 3),3,0,iVar6,1,param_2);
    iVar8 = *piVar1;
    iVar6 = FUN_0e069b00(*(undefined1 *)(iVar8 + 1),*(undefined1 *)(iVar8 + 2),auStack_16 + -3);
    puVar4 = DAT_0e06a668;
    puVar3 = DAT_0e06a660;
    piVar9 = piVar1;
    piVar7 = piVar2;
    if (iVar6 == 0) {
      *(undefined4 *)(DAT_0e06a668 + 4) = extraout_r2;
      *puVar4 = 1;
      uVar5 = DAT_0e06a66c;
    }
    else {
      *(undefined4 *)(DAT_0e06a660 + 4) = extraout_r2;
      uVar5 = DAT_0e06a664;
      *puVar3 = 2;
    }
  }
  else {
    if (param_1 != 2) {
      return;
    }
    iVar6 = *DAT_0e06a670;
    if (iVar6 == 0) {
      return;
    }
    if (*DAT_0e06a674 == 0) {
      return;
    }
    FUN_0e069c48(*(undefined2 *)(iVar6 + 3),3,0,iVar6,2,param_2);
    iVar8 = *piVar9;
    iVar6 = FUN_0e069b00(*(undefined1 *)(iVar8 + 1),*(undefined1 *)(iVar8 + 2),auStack_16 + -3);
    puVar4 = DAT_0e06a680;
    puVar3 = DAT_0e06a678;
    if (iVar6 != 0) {
      iVar6 = *piVar7;
      *(undefined4 *)(DAT_0e06a678 + 4) = extraout_r2_00;
      *puVar3 = 2;
      FUN_0e07aad0(iVar6,*(undefined2 *)(iVar8 + 3),DAT_0e06a67c);
      iVar6 = *piVar9;
      goto LAB_0e06a63e;
    }
    *(undefined4 *)(DAT_0e06a680 + 4) = extraout_r2_00;
    *puVar4 = 1;
    uVar5 = DAT_0e06a684;
  }
  FUN_0e07aad0(*piVar7,*(undefined2 *)(iVar8 + 3),uVar5);
  iVar6 = *piVar9;
LAB_0e06a63e:
  FUN_0e07af38(*piVar7,*(undefined2 *)(iVar6 + 3),1);
  return;
}

