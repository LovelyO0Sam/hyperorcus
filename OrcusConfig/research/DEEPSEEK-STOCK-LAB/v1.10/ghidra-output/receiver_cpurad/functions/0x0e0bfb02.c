
undefined4 FUN_0e0bfb02(int param_1,undefined4 param_2,uint param_3,ushort *param_4)

{
  int iVar1;
  int iVar2;
  ushort uVar3;
  ushort uVar4;
  ushort uVar5;
  int extraout_r3;
  int iVar6;
  ushort *puVar7;
  
  iVar6 = *(int *)(param_1 + 8);
  puVar7 = param_4;
  iVar1 = FUN_0e0bfa0c();
  if (iVar1 == 0) {
    return 0xffffffed;
  }
  (**(code **)(iVar6 + 0x3c))(param_1);
  iVar2 = FUN_0e0bf95e(iVar1,param_2,param_3,*param_4,puVar7);
  if (iVar2 == 0) {
    (**(code **)(iVar6 + 0x40))(param_1);
    return 0xffffff7a;
  }
  if (extraout_r3 == 0) {
    if (*(int *)(*(int *)(param_1 + 0x10) + 0x80) << 0x1f < 0) {
      uVar5 = 0x400;
      uVar3 = 0x200;
    }
    else {
      uVar5 = 0x40;
      uVar3 = uVar5;
    }
    if ((param_3 & 3) == 2) {
      uVar4 = *(ushort *)(iVar1 + 0x10);
      if (uVar3 <= *(ushort *)(iVar1 + 0x10)) {
        uVar4 = uVar3;
      }
    }
    else {
      if ((param_3 & 3) != 3) goto LAB_0e0bfb52;
      uVar4 = *(ushort *)(iVar1 + 0x10);
      if (uVar5 <= *(ushort *)(iVar1 + 0x10)) {
        uVar4 = uVar5;
      }
    }
    *param_4 = uVar4;
  }
LAB_0e0bfb52:
  (**(code **)(iVar6 + 0x40))(param_1);
  return 0;
}

