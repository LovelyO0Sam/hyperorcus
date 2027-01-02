
void FUN_0e077588(undefined4 param_1)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  undefined4 uVar4;
  undefined4 extraout_r1;
  int iVar5;
  undefined4 uVar6;
  int *piVar7;
  
  piVar3 = DAT_0e077610;
  uVar4 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar4 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  if (-1 < (int)((uint)*(byte *)(*(int *)(*DAT_0e077610 + 4) + 0x70) << 0x1f)) {
    FUN_0e07dbc4(param_1,uVar4,0x20,0);
    return;
  }
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  piVar7 = (int *)*DAT_0e077610;
  if (piVar7 == (int *)0x0) {
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  else {
    iVar5 = *piVar7;
    if (piVar7 == (int *)DAT_0e077610[1]) {
      DAT_0e077610[1] = iVar5;
    }
    *piVar3 = iVar5;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    (**(code **)(piVar7[1] + 0x1c))(piVar7[1],piVar7 + 2);
    FUN_0e085572(DAT_0e077614,piVar7);
    uVar4 = extraout_r1;
  }
  if (*piVar3 == 0) {
    return;
  }
  FUN_0e07db5c(param_1,uVar4,0,0);
  return;
}

