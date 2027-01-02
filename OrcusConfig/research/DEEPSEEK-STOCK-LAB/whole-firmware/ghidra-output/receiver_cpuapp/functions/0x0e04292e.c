
undefined4 thunk_FUN_0e03e4dc(int *param_1,int param_2,undefined4 param_3)

{
  short sVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  undefined8 uVar7;
  int iStack_1c;
  undefined4 uStack_18;
  
  iStack_1c = param_2;
  uStack_18 = param_3;
  uVar7 = FUN_0e03e31c(param_2);
  iVar3 = DAT_0e03e550;
  iVar5 = (int)((ulonglong)uVar7 >> 0x20);
  iVar6 = (int)uVar7 + 8;
  if ((int)((uint)*(ushort *)(DAT_0e03e550 + iVar6 * 2) << 0x1f) < 0) {
    FUN_0e0428e6(param_1);
    iVar2 = FUN_0e03e3a0(iVar5);
    if (iVar2 != 0) {
      sVar1 = FUN_0e03e370(iVar5);
      iVar2 = *param_1 + sVar1 * 4;
      *(undefined4 *)(iVar2 + 0x510) = 0;
      *(undefined4 *)(iVar2 + 0x510) = 0;
    }
    FUN_0e03e420(iVar5);
    *(undefined2 *)(iVar3 + iVar6 * 2) = 0;
    iStack_1c = iVar5;
    iVar3 = FUN_0e03e2fc(&iStack_1c);
    iVar3 = iVar3 + iStack_1c * 4;
    *(uint *)(iVar3 + 0x80) = DAT_0e03e554 & *(uint *)(iVar3 + 0x80) | 2;
    uVar4 = DAT_0e03e558;
  }
  else {
    uVar4 = DAT_0e03e55c;
  }
  return uVar4;
}

