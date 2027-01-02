
void FUN_0e07c148(int param_1,int param_2)

{
  byte bVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  int iVar8;
  int iVar9;
  int *piVar10;
  int *piVar11;
  
  iVar8 = DAT_0e07c228;
  piVar11 = *(int **)(DAT_0e07c228 + param_1 * 0xc);
  iVar9 = DAT_0e07c228 + param_1 * 0xc;
  piVar10 = *(int **)(iVar9 + 4);
  iVar3 = FUN_0e08526a(piVar11);
  if (iVar3 == 0xf) {
    bVar1 = *(byte *)(iVar9 + 8);
  }
  else {
    bVar1 = *(byte *)(iVar9 + 9);
  }
  iVar3 = FUN_0e08526a(piVar10);
  iVar9 = param_1 * 0xc + iVar8;
  if (iVar3 == 0xf) {
    bVar2 = *(byte *)(iVar9 + 8);
  }
  else {
    bVar2 = *(byte *)(iVar9 + 9);
  }
  iVar9 = 1 << (uint)bVar1;
  iVar3 = 1 << (uint)bVar2;
  if (param_2 == 0) {
    *(int *)(*piVar11 + 0x508) = iVar9;
    *(int *)(*piVar10 + 0x508) = iVar3;
  }
  else {
    *(int *)(*piVar11 + 0x504) = iVar9;
    *(int *)(*piVar10 + 0x504) = iVar3;
  }
  iVar4 = FUN_0e0851ec(piVar11,piVar10);
  if (iVar4 != 0) {
    piVar5 = (int *)FUN_0e07c8d4();
    iVar8 = 1 << (uint)*(byte *)(param_1 * 0xc + iVar8 + 8);
    if (param_2 == 0) {
      *(int *)(*piVar5 + 0x508) = iVar8;
    }
    else {
      *(int *)(*piVar5 + 0x504) = iVar8;
    }
  }
  iVar8 = FUN_0e08526a(piVar11);
  iVar4 = FUN_0e08526a(piVar10);
  if (iVar8 != iVar4) {
    puVar6 = (undefined4 *)FUN_0e07c93c(piVar11);
    puVar7 = (undefined4 *)FUN_0e07c93c(piVar10);
    piVar10 = (int *)FUN_0e07c8dc(*puVar6);
    piVar11 = (int *)FUN_0e07c8dc(*puVar7);
    if (param_2 == 0) {
      *(int *)(*piVar10 + 0x508) = iVar9;
      *(int *)(*piVar11 + 0x508) = iVar3;
    }
    else {
      *(int *)(*piVar10 + 0x504) = iVar9;
      *(int *)(*piVar11 + 0x504) = iVar3;
    }
  }
  return;
}

