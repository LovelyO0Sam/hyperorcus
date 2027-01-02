
undefined4 FUN_0e07f1c8(int param_1)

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
      *DAT_0e07f2e0 = *(int *)(param_1 + 9);
    }
    if (*(int *)(param_1 + 0x11) != 0) {
      *DAT_0e07f2e4 = *(int *)(param_1 + 0x11);
    }
    if (*(int *)(param_1 + 0x15) != 0) {
      *DAT_0e07f2e8 = *(int *)(param_1 + 0x15);
    }
    piVar3 = DAT_0e07f2ec;
    if (*(int *)(param_1 + 0x19) != 0) {
      *DAT_0e07f2ec = *(int *)(param_1 + 0x19);
    }
    if (*(int *)(param_1 + 0x1d) != 0) {
      *DAT_0e07f2f0 = *(int *)(param_1 + 0x1d);
    }
    *DAT_0e07f2f4 = *(undefined4 *)(param_1 + 1);
    uVar4 = *(undefined4 *)(param_1 + 5);
    *DAT_0e07f2f8 = uVar4;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    if ((code *)*piVar3 != (code *)0x0) {
      (*(code *)*piVar3)(uVar4,uVar6);
    }
    FUN_0e085668(DAT_0e07f300,DAT_0e07f2fc,0xc,10);
    FUN_0e085668(DAT_0e07f308,DAT_0e07f304,4,8);
    FUN_0e07dc88(DAT_0e07f314,DAT_0e07f310,0x400,DAT_0e07f30c,0,0,0,7,0);
    FUN_0e085a58(DAT_0e07f314,DAT_0e07f318);
    FUN_0e07e354(DAT_0e07f314);
    FUN_0e07dc88(DAT_0e07f324,DAT_0e07f320,0x400,DAT_0e07f31c,0,0,0,6,0);
    FUN_0e085a58(DAT_0e07f324,DAT_0e07f328);
    FUN_0e07e354(DAT_0e07f324);
    FUN_0e087df4(DAT_0e07f32c,0);
    iVar5 = FUN_0e07f0b0();
    if (iVar5 != 0) {
      *DAT_0e07f330 = 1;
      uVar6 = DAT_0e07f338;
      *DAT_0e07f334 = 0;
      *DAT_0e07f33c = 0;
      FUN_0e087df4(uVar6,0);
      FUN_0e087df4(DAT_0e07f340);
      FUN_0e087df4(DAT_0e07f344);
      return 1;
    }
  }
  return 0;
}

