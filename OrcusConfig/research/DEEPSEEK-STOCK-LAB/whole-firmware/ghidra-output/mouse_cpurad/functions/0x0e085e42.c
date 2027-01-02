
undefined4 FUN_0e085e42(int param_1,undefined4 param_2)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int local_28;
  undefined4 local_24;
  undefined4 uStack_20;
  
  uVar3 = DAT_0e07ea2c;
  uStack_20 = 0xffffffff;
  local_28 = 0;
  uVar7 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar7 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar6 = *(undefined4 *)(param_1 + 8);
  *(undefined4 *)(param_1 + 8) = param_2;
  local_24 = param_2;
  FUN_0e085bb6(param_1,uVar3,&local_28);
  iVar4 = local_28;
  while (iVar4 != 0) {
    *(undefined4 *)(iVar4 + 0x88) = 0;
    *(undefined4 *)(iVar4 + 100) = param_2;
    iVar5 = *(int *)(iVar4 + 0x60);
    FUN_0e085aa6(iVar4,0);
    iVar4 = iVar5;
  }
  FUN_0e07e098(param_1 + 0xc,uVar7);
  return uVar6;
}

