
undefined4 FUN_0e0bbc58(undefined4 param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar2 = DAT_0e0bbc84;
  iVar4 = *(int *)(DAT_0e0bbc84 + 8);
  *(undefined4 *)(iVar4 + 0x88) = 0xfffffff5;
  iVar3 = DAT_0e0bbc88;
  *(undefined4 *)(iVar4 + 0x84) = param_1;
  *(uint *)(iVar3 + 4) = *(uint *)(iVar3 + 4) | 0x10000000;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  return *(undefined4 *)(*(int *)(iVar2 + 8) + 0x88);
}

