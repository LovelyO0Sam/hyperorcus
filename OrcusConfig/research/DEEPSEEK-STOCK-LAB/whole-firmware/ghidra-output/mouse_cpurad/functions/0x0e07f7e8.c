
undefined4 FUN_0e07f7e8(int param_1)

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
      *DAT_0e07f894 = *(int *)(param_1 + 9);
    }
    if (*(int *)(param_1 + 0x11) != 0) {
      *DAT_0e07f898 = *(int *)(param_1 + 0x11);
    }
    if (*(int *)(param_1 + 0x15) != 0) {
      *DAT_0e07f89c = *(int *)(param_1 + 0x15);
    }
    piVar3 = DAT_0e07f8a0;
    if (*(int *)(param_1 + 0x19) != 0) {
      *DAT_0e07f8a0 = *(int *)(param_1 + 0x19);
    }
    if (*(int *)(param_1 + 0x1d) != 0) {
      *DAT_0e07f8a4 = *(int *)(param_1 + 0x1d);
    }
    *DAT_0e07f8a8 = *(undefined4 *)(param_1 + 1);
    uVar4 = *(undefined4 *)(param_1 + 5);
    *DAT_0e07f8ac = uVar4;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
    if ((code *)*piVar3 != (code *)0x0) {
      (*(code *)*piVar3)(uVar4,uVar5);
    }
    uVar5 = DAT_0e07f8b4;
    *DAT_0e07f8b0 = 1;
    *DAT_0e07f8b8 = 0;
    *DAT_0e07f8bc = 0;
    FUN_0e087d88(uVar5);
    FUN_0e087d88(DAT_0e07f8c0);
    FUN_0e087d88(DAT_0e07f8c4);
    FUN_0e087d88(DAT_0e07f8c8);
    thunk_FUN_0e08561a(DAT_0e07f8cc);
    FUN_0e06dabc(0x5b,0x40);
    FUN_0e06db2c(0x15,DAT_0e07f8d0);
    FUN_0e07f79c();
    uVar5 = 1;
  }
  return uVar5;
}

