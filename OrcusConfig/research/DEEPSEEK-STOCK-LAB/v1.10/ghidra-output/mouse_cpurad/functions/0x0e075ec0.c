
int FUN_0e075ec0(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  ushort uVar1;
  bool bVar2;
  uint uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 extraout_r1;
  int iVar7;
  undefined4 uVar8;
  ulonglong uVar9;
  undefined4 local_30;
  undefined4 uStack_2c;
  int local_24 [2];
  
  local_24[0] = param_2;
  FUN_0e085d12(&local_30);
  uVar5 = uStack_2c;
  uVar4 = local_30;
  uVar8 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar8 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*(ushort *)(param_1 + 0x12) == 0) {
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      setBasePriority(uVar8);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar9 = FUN_0e07d724(param_1,extraout_r1,param_3,param_4);
    if ((int)uVar9 != 0) goto LAB_0e075f08;
LAB_0e075f88:
    iVar7 = 0;
  }
  else {
    if ((*(ushort *)(param_1 + 0x12) < *(ushort *)(param_1 + 0x10)) &&
       (uVar9 = FUN_0e07d724(param_1,extraout_r1,0,0), (int)uVar9 != 0)) {
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar8);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    else {
      uVar1 = *(ushort *)(param_1 + 0x12);
      *(ushort *)(param_1 + 0x12) = uVar1 - 1;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar8);
      }
      InstructionSynchronizationBarrier(0xf);
      iVar7 = ((uint)*(ushort *)(param_1 + 0x10) - (uint)uVar1) *
              (*(byte *)(param_1 + 0x14) + 0x1b & 0xfffffffc) + *(int *)(param_1 + 0x20);
      uVar9 = (ulonglong)CONCAT24(uVar1,iVar7);
      *(char *)(iVar7 + 10) = (char)DAT_0e075fb8 * (char)(param_1 - DAT_0e075fb4 >> 2);
      *(undefined1 *)(iVar7 + 0xb) = *(undefined1 *)(param_1 + 0x14);
    }
LAB_0e075f08:
    iVar7 = (int)uVar9;
    if (local_24[0] == 0) {
      *(undefined4 *)(iVar7 + 0x14) = 0;
    }
    else {
      FUN_0e085d5a(&local_30,(int)(uVar9 >> 0x20),uVar4,uVar5);
      iVar6 = (**(code **)**(undefined4 **)
                            ((uint)*(byte *)(iVar7 + 10) * 0x24 + DAT_0e075fb4 + 0x1c))
                        (iVar7,local_24,local_30,uStack_2c);
      *(int *)(iVar7 + 0x14) = iVar6;
      if (iVar6 == 0) {
        FUN_0e075e30(iVar7);
        goto LAB_0e075f88;
      }
    }
    *(undefined2 *)(iVar7 + 8) = 1;
    *(short *)(iVar7 + 0x12) = (short)local_24[0];
    *(undefined4 *)(iVar7 + 4) = 0;
    FUN_0e0886b6(iVar7 + 0x18,0,*(undefined1 *)(iVar7 + 0xb));
    *(undefined2 *)(iVar7 + 0x10) = 0;
    *(undefined4 *)(iVar7 + 0xc) = *(undefined4 *)(iVar7 + 0x14);
  }
  return iVar7;
}

