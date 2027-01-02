
undefined8 FUN_0e07a168(int param_1,undefined1 param_2)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  undefined8 uVar9;
  
  iVar6 = *(int *)(param_1 + 4);
  iVar2 = FUN_0e0859e0();
  iVar8 = *(int *)(param_1 + 0x10);
  iVar7 = **(int **)(param_1 + 4);
  if ((iVar2 != 0) || (*DAT_0e07a240 == '\0')) {
    while( true ) {
      uVar4 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar4 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar9 = FUN_0e084c48(*(undefined4 *)(param_1 + 4),uVar4);
      if ((int)uVar9 != 0) break;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority((int)((ulonglong)uVar9 >> 0x20));
      }
      InstructionSynchronizationBarrier(0xf);
    }
LAB_0e07a1ec:
    uVar5 = *(uint *)(iVar8 + 4);
    if (-1 < (int)(uVar5 << 0x1c)) {
      *(uint *)(iVar8 + 4) = uVar5 | 8;
      FUN_0e07512c(param_1);
    }
    *(undefined4 *)(iVar7 + 0x304) = 0x1000;
    **(undefined1 **)(iVar6 + 0x24) = param_2;
    iVar2 = **(int **)(param_1 + 4);
    *(undefined4 *)(iVar2 + 0x73c) = *(undefined4 *)(iVar6 + 0x24);
    *(undefined4 *)(iVar2 + 0x740) = 1;
    *(undefined4 *)(iVar2 + 0x168) = 0;
    *(undefined4 *)(iVar2 + 0x130) = 0;
    *(undefined4 *)(iVar2 + 0x50) = 1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
    return CONCAT44(*(undefined4 *)(iVar2 + 0x130),*(undefined4 *)(iVar2 + 0x168));
  }
  do {
    iVar2 = 100;
    do {
      iVar3 = FUN_0e084c48(*(undefined4 *)(param_1 + 4));
      if (iVar3 != 0) {
        uVar4 = 0;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          uVar4 = getBasePriority();
        }
        bVar1 = (bool)isCurrentModePrivileged();
        if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
          setBasePriority(0x60);
        }
        InstructionSynchronizationBarrier(0xf);
        uVar9 = FUN_0e084c48(*(undefined4 *)(param_1 + 4),uVar4);
        if ((int)uVar9 != 0) goto LAB_0e07a1ec;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority((int)((ulonglong)uVar9 >> 0x20));
        }
        InstructionSynchronizationBarrier(0xf);
        break;
      }
      thunk_FUN_0e085394(1);
      iVar2 = iVar2 + -1;
    } while (iVar2 != 0);
    FUN_0e07e2c0(0x20,0);
  } while( true );
}

