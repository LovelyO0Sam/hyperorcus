
undefined4 FUN_0e03e004(int param_1,undefined1 param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  
  iVar5 = *(int *)(param_1 + 4);
  iVar3 = FUN_0e042c52();
  if ((iVar3 != 0) || (*DAT_0e03e0b4 == '\0')) {
    while( true ) {
      uVar4 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar4 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
        setBasePriority(0x20);
      }
      InstructionSynchronizationBarrier(0xf);
      if (*(int *)(**(int **)(param_1 + 4) + 0x130) != 0) break;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar4);
      }
      InstructionSynchronizationBarrier(0xf);
    }
LAB_0e03e062:
    **(undefined1 **)(iVar5 + 0x28) = param_2;
    iVar3 = **(int **)(param_1 + 4);
    *(undefined4 *)(iVar3 + 0x73c) = *(undefined4 *)(iVar5 + 0x28);
    *(undefined4 *)(iVar3 + 0x740) = 1;
    *(undefined4 *)(iVar3 + 0x130) = 0;
    *(undefined4 *)(iVar3 + 0x50) = 1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
    return *(undefined4 *)(iVar3 + 0x130);
  }
  do {
    iVar3 = 100;
    do {
      if (*(int *)(**(int **)(param_1 + 4) + 0x130) != 0) {
        uVar4 = 0;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          uVar4 = getBasePriority();
        }
        bVar1 = (bool)isCurrentModePrivileged();
        if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
          setBasePriority(0x20);
        }
        InstructionSynchronizationBarrier(0xf);
        if (*(int *)(**(int **)(param_1 + 4) + 0x130) != 0) goto LAB_0e03e062;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority(uVar4);
        }
        InstructionSynchronizationBarrier(0xf);
        break;
      }
      thunk_FUN_0e042a5c(1);
      iVar3 = iVar3 + -1;
    } while (iVar3 != 0);
    FUN_0e040598(0x20,0);
  } while( true );
}

