
undefined4 thunk_FUN_0e0b9838(int *param_1,int param_2,undefined4 param_3)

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
  uVar8 = FUN_0e0b9430(param_2);
  iVar4 = DAT_0e0b98cc;
  iVar5 = (int)((ulonglong)uVar8 >> 0x20);
  if ((int)((uint)*(ushort *)
                   (DAT_0e0b98cc + ((uint)*(byte *)(param_1 + 1) * 0x58 + (int)uVar8 + 8) * 2) <<
           0x1f) < 0) {
    FUN_0e0b97a8(param_1);
    iVar1 = param_1[1];
    iVar3 = FUN_0e0b9564((char)iVar1,iVar5);
    uVar6 = extraout_r2;
    iVar7 = extraout_r3;
    if (iVar3 != 0) {
      sVar2 = FUN_0e0b9520((char)iVar1);
      uVar6 = 0;
      iVar7 = *param_1 + sVar2 * 4;
      *(undefined4 *)(iVar7 + 0x510) = 0;
      *(undefined4 *)(iVar7 + 0x510) = 0;
    }
    FUN_0e0b9444(param_1,iVar5,uVar6,iVar7,piVar9);
    *(undefined2 *)(iVar4 + ((uint)*(byte *)(param_1 + 1) * 0x58 + (int)uVar8 + 8) * 2) = 0;
    iStack_24 = iVar5;
    iVar4 = FUN_0e0b9410(&iStack_24);
    iVar4 = iVar4 + iStack_24 * 4;
    *(uint *)(iVar4 + 0x80) = DAT_0e0b98d0 & *(uint *)(iVar4 + 0x80) | 2;
    uVar6 = DAT_0e0b98d4;
  }
  else {
    uVar6 = DAT_0e0b98d8;
  }
  return uVar6;
}

