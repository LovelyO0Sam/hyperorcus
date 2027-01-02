
undefined4 FUN_0e0802a0(int param_1,byte *param_2)

{
  byte *pbVar1;
  byte bVar2;
  undefined2 uVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  byte *pbVar7;
  
  bVar2 = param_2[4];
  if (((*param_2 < 2) && (param_2[1] < 2)) && (bVar2 - 1 < 5)) {
    FUN_0e0886b6(param_1,0,0x1c);
    pbVar7 = param_2 + 5;
    *(bool *)param_1 = *param_2 != 0;
    *(byte *)(param_1 + 2) = param_2[1];
    uVar3 = *(undefined2 *)(param_2 + 2);
    *(byte *)(param_1 + 6) = bVar2;
    *(undefined2 *)(param_1 + 4) = uVar3;
    iVar4 = param_1;
    do {
      iVar6 = iVar4 + 4;
      *(undefined2 *)(iVar4 + 8) = *(undefined2 *)pbVar7;
      pbVar1 = pbVar7 + 2;
      pbVar7 = pbVar7 + 4;
      *(undefined2 *)(iVar4 + 10) = *(undefined2 *)pbVar1;
      iVar4 = iVar6;
    } while (iVar6 != param_1 + (uint)bVar2 * 4);
    iVar4 = FUN_0e0686bc(param_1);
    if (iVar4 != 0) {
      uVar5 = FUN_0e07ffd4(param_1);
      return uVar5;
    }
  }
  return 0;
}

