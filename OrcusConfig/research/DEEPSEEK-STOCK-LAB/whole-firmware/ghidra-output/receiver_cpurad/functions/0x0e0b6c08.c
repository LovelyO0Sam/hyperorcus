
void FUN_0e0b6c08(int param_1,char *param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  
  if (*param_2 == '\x06') {
    iVar3 = *(int *)(*(int *)(param_1 + 0x10) + 0x9c);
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
    puVar4 = *(undefined4 **)(param_2 + 4);
    *puVar4 = 0;
    if (*(undefined4 **)(iVar3 + 0x24) == (undefined4 *)0x0) {
      *(undefined4 **)(iVar3 + 0x20) = puVar4;
      *(undefined4 **)(iVar3 + 0x24) = puVar4;
    }
    else {
      **(undefined4 **)(iVar3 + 0x24) = puVar4;
      *(undefined4 **)(iVar3 + 0x24) = puVar4;
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  FUN_0e0bb370(DAT_0e0b6c4c,param_2,0,0);
  return;
}

