
undefined4 thunk_FUN_0e07a9f4(int *param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  short sVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 extraout_r2;
  undefined4 uVar6;
  int extraout_r3;
  int iVar7;
  undefined8 uVar8;
  int *piVar9;
  int iStack_24;
  undefined4 uStack_20;
  
  piVar9 = param_1;
  iStack_24 = param_2;
  uStack_20 = param_3;
  uVar8 = FUN_0e07a5ec(param_2);
  iVar4 = DAT_0e07aa88;
  iVar5 = (int)((ulonglong)uVar8 >> 0x20);
  if ((int)((uint)*(ushort *)
                   (DAT_0e07aa88 + ((uint)*(byte *)(param_1 + 1) * 0x58 + (int)uVar8 + 8) * 2) <<
           0x1f) < 0) {
    FUN_0e07a964(param_1);
    iVar1 = param_1[1];
    iVar3 = FUN_0e07a720((char)iVar1,iVar5);
    uVar6 = extraout_r2;
    iVar7 = extraout_r3;
    if (iVar3 != 0) {
      sVar2 = FUN_0e07a6dc((char)iVar1);
      uVar6 = 0;
      iVar7 = *param_1 + sVar2 * 4;
      *(undefined4 *)(iVar7 + 0x510) = 0;
      *(undefined4 *)(iVar7 + 0x510) = 0;
    }
    FUN_0e07a600(param_1,iVar5,uVar6,iVar7,piVar9);
    *(undefined2 *)(iVar4 + ((uint)*(byte *)(param_1 + 1) * 0x58 + (int)uVar8 + 8) * 2) = 0;
    iStack_24 = iVar5;
    iVar4 = FUN_0e07a5cc(&iStack_24);
    iVar4 = iVar4 + iStack_24 * 4;
    *(uint *)(iVar4 + 0x80) = DAT_0e07aa8c & *(uint *)(iVar4 + 0x80) | 2;
    uVar6 = DAT_0e07aa90;
  }
  else {
    uVar6 = DAT_0e07aa94;
  }
  return uVar6;
}

