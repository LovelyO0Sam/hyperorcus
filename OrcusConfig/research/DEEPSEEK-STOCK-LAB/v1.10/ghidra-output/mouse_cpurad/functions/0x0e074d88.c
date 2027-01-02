
undefined4 FUN_0e074d88(int param_1)

{
  bool bVar1;
  int *piVar2;
  int *piVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  undefined4 uVar7;
  
  iVar4 = FUN_0e074f7c();
  piVar2 = DAT_0e074e38;
  if ((iVar4 == 0) && (*DAT_0e074e38 == 0)) {
    return 0;
  }
  iVar4 = FUN_0e074e64();
  piVar3 = DAT_0e074e3c;
  if (param_1 != -1) {
    if (iVar4 == -1) {
      iVar4 = param_1;
    }
    else if (param_1 <= iVar4) {
      iVar4 = param_1;
    }
  }
  uVar7 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar7 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar5 = *piVar2;
  if (iVar5 == 0) {
    iVar5 = FUN_0e0811bc(0,iVar4);
    *piVar3 = iVar5;
  }
  else {
    *DAT_0e074e3c = iVar5;
    *piVar2 = 0;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar7);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*piVar3 == 0) {
    return 0;
  }
  uVar6 = *(uint *)(*piVar3 + 8);
  if (uVar6 < 0xfffffff0) {
    uVar6 = uVar6 + 0x10 >> 5;
    if (uVar6 == 0) goto LAB_0e074df2;
  }
  else {
    uVar6 = 0x8000000;
  }
  if (iVar4 != -1) {
    FUN_0e07a428(iVar4 - uVar6,1);
  }
LAB_0e074df2:
  FUN_0e07e158();
  FUN_0e074d08(1);
  *DAT_0e074e40 = *DAT_0e074e40 | 1;
  FUN_0e0761e0(*(undefined1 *)*piVar3,((undefined1 *)*piVar3)[1]);
  FUN_0e074d4c();
  FUN_0e07e180();
  return 1;
}

