
void FUN_0e06886c(char *param_1,int param_2,int param_3,undefined2 *param_4,undefined2 *param_5)

{
  longlong lVar1;
  undefined2 uVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  undefined8 uVar8;
  
  if (((param_1 != (char *)0x0) && (param_4 != (undefined2 *)0x0)) && (param_5 != (undefined2 *)0x0)
     ) {
    if (*param_1 == '\0') {
      uVar7 = 100;
    }
    else {
      uVar7 = (uint)*(ushort *)(param_1 + 0x3c);
    }
    uVar6 = (uint)*(ushort *)(param_1 + 0x44);
    if (uVar6 == 0) {
      uVar6 = 1;
    }
    lVar1 = (longlong)param_2 * (longlong)(int)uVar7 + (longlong)*(int *)(param_1 + 0x30);
    iVar5 = (int)lVar1;
    uVar8 = FUN_0e068208(iVar5,(int)((ulonglong)lVar1 >> 0x20),uVar6 * 100,0);
    iVar4 = (int)((ulonglong)uVar8 >> 0x20);
    uVar3 = (uint)uVar8;
    if (iVar4 < (int)(uint)(uVar3 < 0x8000)) {
      if ((int)((iVar4 + 1) - (uint)(uVar3 < 0xffff8000)) < 0 ==
          (SBORROW4(iVar4,-1) != SBORROW4(iVar4 + 1,(uint)(uVar3 < 0xffff8000)))) {
        iVar5 = iVar5 - uVar6 * 100 * uVar3;
        uVar2 = (undefined2)uVar8;
      }
      else {
        iVar5 = 0;
        uVar2 = (undefined2)DAT_0e068938;
      }
    }
    else {
      iVar5 = 0;
      uVar2 = 0x7fff;
    }
    *(int *)(param_1 + 0x30) = iVar5;
    *param_4 = uVar2;
    uVar6 = (uint)*(ushort *)(param_1 + 0x44);
    if (uVar6 == 0) {
      uVar6 = 1;
    }
    lVar1 = (longlong)param_3 * (longlong)(int)uVar7 + (longlong)*(int *)(param_1 + 0x34);
    iVar5 = (int)lVar1;
    uVar8 = FUN_0e068208(iVar5,(int)((ulonglong)lVar1 >> 0x20),uVar6 * 100,0);
    iVar4 = (int)((ulonglong)uVar8 >> 0x20);
    uVar7 = (uint)uVar8;
    if (iVar4 < (int)(uint)(uVar7 < 0x8000)) {
      if ((int)((iVar4 + 1) - (uint)(uVar7 < 0xffff8000)) < 0 ==
          (SBORROW4(iVar4,-1) != SBORROW4(iVar4 + 1,(uint)(uVar7 < 0xffff8000)))) {
        iVar5 = iVar5 - uVar6 * 100 * uVar7;
        uVar2 = (undefined2)uVar8;
      }
      else {
        iVar5 = 0;
        uVar2 = (undefined2)DAT_0e068938;
      }
    }
    else {
      iVar5 = 0;
      uVar2 = 0x7fff;
    }
    *(int *)(param_1 + 0x34) = iVar5;
    *param_5 = uVar2;
  }
  return;
}

