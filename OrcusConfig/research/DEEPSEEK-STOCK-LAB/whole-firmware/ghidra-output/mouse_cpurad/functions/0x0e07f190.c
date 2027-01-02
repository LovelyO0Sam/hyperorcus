
undefined4 FUN_0e07f190(int param_1)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 uVar6;
  
  if (param_1 != 0) {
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
    if (*(int *)(param_1 + 9) != 0) {
      *DAT_0e07f2a8 = *(int *)(param_1 + 9);
    }
    if (*(int *)(param_1 + 0x11) != 0) {
      *DAT_0e07f2ac = *(int *)(param_1 + 0x11);
    }
    if (*(int *)(param_1 + 0x15) != 0) {
      *DAT_0e07f2b0 = *(int *)(param_1 + 0x15);
    }
    piVar3 = DAT_0e07f2b4;
    if (*(int *)(param_1 + 0x19) != 0) {
      *DAT_0e07f2b4 = *(int *)(param_1 + 0x19);
    }
    if (*(int *)(param_1 + 0x1d) != 0) {
      *DAT_0e07f2b8 = *(int *)(param_1 + 0x1d);
    }
    *DAT_0e07f2bc = *(undefined4 *)(param_1 + 1);
    uVar4 = *(undefined4 *)(param_1 + 5);
    *DAT_0e07f2c0 = uVar4;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    if ((code *)*piVar3 != (code *)0x0) {
      (*(code *)*piVar3)(uVar4,uVar6);
    }
    FUN_0e0855fc(DAT_0e07f2c8,DAT_0e07f2c4,0xc,10);
    FUN_0e0855fc(DAT_0e07f2d0,DAT_0e07f2cc,4,8);
    FUN_0e07dc50(DAT_0e07f2dc,DAT_0e07f2d8,0x400,DAT_0e07f2d4,0,0,0,7,0);
    FUN_0e0859ec(DAT_0e07f2dc,DAT_0e07f2e0);
    FUN_0e07e31c(DAT_0e07f2dc);
    FUN_0e07dc50(DAT_0e07f2ec,DAT_0e07f2e8,0x400,DAT_0e07f2e4,0,0,0,6,0);
    FUN_0e0859ec(DAT_0e07f2ec,DAT_0e07f2f0);
    FUN_0e07e31c(DAT_0e07f2ec);
    FUN_0e087d88(DAT_0e07f2f4,0);
    iVar5 = FUN_0e07f078();
    if (iVar5 != 0) {
      *DAT_0e07f2f8 = 1;
      uVar6 = DAT_0e07f300;
      *DAT_0e07f2fc = 0;
      *DAT_0e07f304 = 0;
      FUN_0e087d88(uVar6,0);
      FUN_0e087d88(DAT_0e07f308);
      FUN_0e087d88(DAT_0e07f30c);
      return 1;
    }
  }
  return 0;
}

