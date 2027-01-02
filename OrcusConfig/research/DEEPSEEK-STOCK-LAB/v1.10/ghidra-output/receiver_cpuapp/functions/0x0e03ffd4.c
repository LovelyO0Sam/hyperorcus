
void FUN_0e03ffd4(int *param_1)

{
  int iVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  
  iVar1 = DAT_0e040054;
  if ((-1 < *(char *)((int)param_1 + 0xd)) && ((*(byte *)((int)param_1 + 0xd) & 0x1f) == 0)) {
    *(byte *)((int)param_1 + 0xd) = *(byte *)((int)param_1 + 0xd) | 0x80;
    puVar4 = (undefined4 *)(iVar1 + 0x18);
    puVar3 = (undefined4 *)*puVar4;
    puVar2 = *(undefined4 **)(iVar1 + 0x1c);
    if (puVar3 != puVar4) {
      for (; puVar3 != (undefined4 *)0x0; puVar3 = (undefined4 *)*puVar3) {
        if ((*(char *)((int)param_1 + 0xe) != *(char *)((int)puVar3 + 0xe)) &&
           (*(char *)((int)param_1 + 0xe) < *(char *)((int)puVar3 + 0xe))) {
          puVar2 = (undefined4 *)puVar3[1];
          *param_1 = (int)puVar3;
          param_1[1] = (int)puVar2;
          *puVar2 = param_1;
          puVar3[1] = param_1;
          goto LAB_0e040026;
        }
        if (puVar2 == puVar3) break;
      }
    }
    *param_1 = (int)puVar4;
    param_1[1] = (int)puVar2;
    *puVar2 = param_1;
    *(int **)(iVar1 + 0x1c) = param_1;
LAB_0e040026:
    puVar2 = *(undefined4 **)(iVar1 + 0x18);
    if ((puVar2 == puVar4) || (puVar2 == (undefined4 *)0x0)) {
      puVar2 = *(undefined4 **)(iVar1 + 0xc);
    }
    puVar4 = *(undefined4 **)(iVar1 + 8);
    if ((((*(byte *)((int)puVar4 + 0xd) & 0x1f) == 0) && (0x7f < *(ushort *)((int)puVar4 + 0xe))) &&
       (puVar2[6] == 0)) {
      *(undefined4 **)(iVar1 + 0x14) = puVar4;
    }
    else {
      if (puVar4 != puVar2) {
        FUN_0e040800(puVar2);
      }
      *(undefined4 **)(iVar1 + 0x14) = puVar2;
    }
  }
  return;
}

