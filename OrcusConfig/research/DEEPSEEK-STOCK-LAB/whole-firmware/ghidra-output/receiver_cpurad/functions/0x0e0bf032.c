
int FUN_0e0bf032(int param_1,int param_2,undefined4 *param_3)

{
  undefined1 uVar1;
  int iVar2;
  undefined4 *puVar3;
  char cVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  
  iVar8 = param_3[1];
  FUN_0e0bef2e();
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0) {
    iVar2 = -0x10;
    goto LAB_0e0bf06e;
  }
  if (param_2 == 1) {
    iVar2 = FUN_0e0be7fa(param_1);
    if (iVar2 != 0) {
      if ((int)((uint)*(byte *)(iVar8 + 7) << 0x1a) < 0) goto LAB_0e0bf05e;
LAB_0e0bf09c:
      for (puVar5 = *(undefined4 **)(param_1 + 0x58); puVar5 != (undefined4 *)0x0;
          puVar5 = (undefined4 *)*puVar5) {
        if (puVar5 == param_3) goto LAB_0e0bf0c6;
      }
      puVar5 = (undefined4 *)(param_1 + 0x60);
LAB_0e0bf0a4:
      puVar3 = (undefined4 *)0x0;
      for (puVar6 = (undefined4 *)*puVar5; puVar6 != (undefined4 *)0x0;
          puVar6 = (undefined4 *)*puVar6) {
        if (param_3 == puVar6) {
          uVar7 = *param_3;
          if (puVar3 == (undefined4 *)0x0) {
            *puVar5 = uVar7;
            if (param_3 == (undefined4 *)puVar5[1]) {
              puVar5[1] = uVar7;
            }
          }
          else {
            *puVar3 = uVar7;
            if (param_3 == (undefined4 *)puVar5[1]) {
              puVar5[1] = puVar3;
            }
          }
          *param_3 = 0;
          goto LAB_0e0bf0ee;
        }
        puVar3 = puVar6;
      }
      iVar2 = param_3[1];
      if (param_2 == 0) {
        cVar4 = *(char *)(*(int *)(param_1 + 0x74) + 0x11) + '\x01';
        *(char *)(iVar2 + 5) = cVar4;
        iVar2 = *(int *)(param_1 + 0x74);
LAB_0e0bf0be:
        *(char *)(iVar2 + 0x11) = cVar4;
      }
      else {
        if (param_2 == 1) {
          cVar4 = *(char *)(*(int *)(param_1 + 0x78) + 0x11) + '\x01';
          *(char *)(iVar2 + 5) = cVar4;
          iVar2 = *(int *)(param_1 + 0x78);
          goto LAB_0e0bf0be;
        }
        *(undefined1 *)(iVar2 + 5) = 1;
      }
LAB_0e0bf0ee:
      if (param_3[2] != 0) {
        iVar2 = FUN_0e0bea70(param_1);
        if (iVar2 != 0) goto LAB_0e0bf06e;
        uVar1 = FUN_0e0beb8a(param_3[2]);
        *(undefined1 *)(iVar8 + 6) = uVar1;
      }
      *param_3 = 0;
      if ((undefined4 *)puVar5[1] == (undefined4 *)0x0) {
        *puVar5 = param_3;
        puVar5[1] = param_3;
      }
      else {
        *(undefined4 *)puVar5[1] = param_3;
        puVar5[1] = param_3;
      }
      iVar2 = 0;
      goto LAB_0e0bf06e;
    }
  }
  else if ((int)((uint)*(byte *)(iVar8 + 7) << 0x1a) < 0) {
LAB_0e0bf05e:
    if (*(int *)(*(int *)(*(int *)(param_1 + 0x18) + 0x10) + 0x80) << 0x1e < 0) {
      if (param_2 == 0) goto LAB_0e0bf086;
      if (param_2 == 1) goto LAB_0e0bf09c;
    }
  }
  else if (param_2 == 0) {
LAB_0e0bf086:
    for (puVar5 = *(undefined4 **)(param_1 + 0x60); puVar5 != (undefined4 *)0x0;
        puVar5 = (undefined4 *)*puVar5) {
      if (puVar5 == param_3) goto LAB_0e0bf0c6;
    }
    puVar5 = (undefined4 *)(param_1 + 0x58);
    goto LAB_0e0bf0a4;
  }
  iVar2 = -0x86;
LAB_0e0bf06e:
  thunk_FUN_0e0bb5dc(param_1 + 4);
  return iVar2;
LAB_0e0bf0c6:
  iVar2 = -0x16;
  goto LAB_0e0bf06e;
}

