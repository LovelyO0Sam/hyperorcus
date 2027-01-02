
void FUN_0e0bbd80(int *param_1)

{
  int *piVar1;
  int iVar2;
  int *piVar3;
  undefined4 *puVar4;
  int *extraout_r1;
  int *piVar5;
  
  if (*(char *)((int)param_1 + 0xd) < '\0') {
    *(byte *)((int)param_1 + 0xd) = *(byte *)((int)param_1 + 0xd) & 0x7f;
    FUN_0e0c2372();
    param_1 = extraout_r1;
  }
  iVar2 = DAT_0e0bbe0c;
  *(byte *)((int)param_1 + 0xd) = *(byte *)((int)param_1 + 0xd) | 0x80;
  piVar1 = (int *)(iVar2 + 0x18);
  piVar5 = (int *)*piVar1;
  piVar3 = *(int **)(iVar2 + 0x1c);
  if (piVar5 != piVar1) {
    for (; piVar5 != (int *)0x0; piVar5 = (int *)*piVar5) {
      if ((*(char *)((int)param_1 + 0xe) != *(char *)((int)piVar5 + 0xe)) &&
         (*(char *)((int)param_1 + 0xe) < *(char *)((int)piVar5 + 0xe))) {
        puVar4 = (undefined4 *)piVar5[1];
        *param_1 = (int)piVar5;
        param_1[1] = (int)puVar4;
        *puVar4 = param_1;
        piVar5[1] = (int)param_1;
        goto LAB_0e0bbddc;
      }
      if (piVar3 == piVar5) break;
    }
  }
  *param_1 = (int)piVar1;
  param_1[1] = (int)piVar3;
  *piVar3 = (int)param_1;
  *(int **)(iVar2 + 0x1c) = param_1;
LAB_0e0bbddc:
  piVar5 = *(int **)(iVar2 + 0x18);
  piVar3 = *(int **)(iVar2 + 8);
  if ((piVar5 == piVar1) || (piVar5 == (int *)0x0)) {
    piVar5 = *(int **)(iVar2 + 0xc);
  }
  if ((((piVar3 == param_1) || ((*(byte *)((int)piVar3 + 0xd) & 0x1f) != 0)) ||
      (*(ushort *)((int)piVar3 + 0xe) < 0x80)) || (piVar5[6] != 0)) {
    if (piVar3 != piVar5) {
      FUN_0e0bc4b8(piVar5);
    }
    piVar3 = piVar5;
  }
  *(int **)(iVar2 + 0x14) = piVar3;
  return;
}

