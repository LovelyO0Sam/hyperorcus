
undefined4 FUN_0e0824ec(int param_1,int param_2,int param_3)

{
  char cVar1;
  char cVar2;
  int iVar3;
  int iVar4;
  code *pcVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  int iVar11;
  
  iVar6 = *(int *)(param_1 + 0x10);
  iVar9 = *(int *)(param_1 + 4);
  iVar7 = *(int *)(iVar6 + 0x10);
  iVar11 = **(int **)(iVar6 + 4);
  cVar1 = *(char *)(param_2 + 0x18);
  iVar10 = *(int *)(iVar7 + 4);
  iVar4 = param_1;
  iVar8 = param_3;
  iVar3 = FUN_0e081632(iVar9);
  if (iVar3 == 1) {
    cVar2 = *(char *)(iVar11 + 0x29);
  }
  else {
    cVar2 = *(char *)(iVar11 + 0x22);
  }
  if ((cVar1 == cVar2) && (pcVar5 = *(code **)(iVar10 + 0x1c), pcVar5 != (code *)0x0)) {
    if (param_3 == 0) {
      (*pcVar5)(iVar6,*(undefined2 *)(param_2 + 0x10),*(undefined4 *)(param_2 + 0xc),pcVar5,iVar4,0,
                iVar8);
    }
    FUN_0e07da7c(iVar7 + 0x24);
  }
  cVar1 = *(char *)(param_2 + 0x18);
  iVar8 = **(int **)(*(int *)(param_1 + 0x10) + 4);
  iVar4 = FUN_0e081632(*(undefined4 *)(param_1 + 4));
  if (iVar4 == 1) {
    cVar2 = *(char *)(iVar8 + 0x1b);
  }
  else {
    cVar2 = *(char *)(iVar8 + 0x14);
  }
  if (cVar1 == cVar2) {
    pcVar5 = *(code **)(iVar10 + 0x18);
    if (pcVar5 == (code *)0x0) {
      FUN_0e07d750(iVar7 + 0x14);
    }
    else {
      (*pcVar5)(iVar6,*(undefined4 *)(param_2 + 0x14));
    }
  }
  iVar4 = *(int *)(iVar9 + 0x18);
  iVar8 = *(int *)(iVar4 + 8);
  (**(code **)(iVar8 + 0x3c))();
  FUN_0e075f94(param_2);
  (**(code **)(iVar8 + 0x40))(iVar4);
  return 0;
}

