
void FUN_0e076538(undefined4 param_1,uint param_2)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  undefined4 uVar8;
  
  if (param_2 == 1) {
    piVar7 = DAT_0e0765a0;
  }
  else {
    if (param_2 != 0x10) {
      return;
    }
    piVar7 = DAT_0e076594;
  }
  uVar8 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar8 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar4 = FUN_0e081518(piVar7,param_1);
  piVar3 = DAT_0e076598;
  if (iVar4 != 0) {
    iVar6 = 0;
    piVar7 = (int *)*piVar7;
    *DAT_0e076598 = (int)piVar7;
    iVar5 = 0;
    for (; piVar7 != (int *)0x0; piVar7 = (int *)*piVar7) {
      iVar6 = iVar6 + 1;
      iVar5 = iVar4;
    }
    if (iVar5 != 0) {
      *piVar3 = 0;
    }
    if (iVar6 == 0) {
      *(uint *)(DAT_0e07659c + 0x490) = *(uint *)(DAT_0e07659c + 0x490) & ~param_2;
    }
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

