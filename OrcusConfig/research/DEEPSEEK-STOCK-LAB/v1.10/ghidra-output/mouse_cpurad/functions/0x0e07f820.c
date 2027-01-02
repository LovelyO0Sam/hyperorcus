
undefined4 FUN_0e07f820(int param_1)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  
  uVar5 = 0;
  if (param_1 != 0) {
    uVar5 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar5 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    if (*(int *)(param_1 + 9) != 0) {
      *DAT_0e07f8cc = *(int *)(param_1 + 9);
    }
    if (*(int *)(param_1 + 0x11) != 0) {
      *DAT_0e07f8d0 = *(int *)(param_1 + 0x11);
    }
    if (*(int *)(param_1 + 0x15) != 0) {
      *DAT_0e07f8d4 = *(int *)(param_1 + 0x15);
    }
    piVar3 = DAT_0e07f8d8;
    if (*(int *)(param_1 + 0x19) != 0) {
      *DAT_0e07f8d8 = *(int *)(param_1 + 0x19);
    }
    if (*(int *)(param_1 + 0x1d) != 0) {
      *DAT_0e07f8dc = *(int *)(param_1 + 0x1d);
    }
    *DAT_0e07f8e0 = *(undefined4 *)(param_1 + 1);
    uVar4 = *(undefined4 *)(param_1 + 5);
    *DAT_0e07f8e4 = uVar4;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
    if ((code *)*piVar3 != (code *)0x0) {
      (*(code *)*piVar3)(uVar4,uVar5);
    }
    uVar5 = DAT_0e07f8ec;
    *DAT_0e07f8e8 = 1;
    *DAT_0e07f8f0 = 0;
    *DAT_0e07f8f4 = 0;
    FUN_0e087df4(uVar5);
    FUN_0e087df4(DAT_0e07f8f8);
    FUN_0e087df4(DAT_0e07f8fc);
    FUN_0e087df4(DAT_0e07f900);
    thunk_FUN_0e085686(DAT_0e07f904);
    FUN_0e06dae0(0x5b,0x40);
    FUN_0e06db50(0x15,DAT_0e07f908);
    FUN_0e07f7d4();
    uVar5 = 1;
  }
  return uVar5;
}

