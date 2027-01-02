
undefined4 FUN_0e042e64(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 extraout_r2;
  undefined4 uVar6;
  
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
    setBasePriority(0x20);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*param_1 == 0) {
    uVar5 = 0xffffffea;
  }
  else {
    iVar3 = FUN_0e0408e8(param_1,param_2,param_1,*param_1,param_4);
    iVar4 = FUN_0e04090c(extraout_r2);
    *(undefined4 *)(iVar4 + 0x10) = 0;
    *(undefined4 *)(iVar4 + 0x14) = 0x80000000;
    if (iVar3 == iVar4) {
      FUN_0e0408f8();
      uVar5 = FUN_0e042e36();
      FUN_0e03e1c0(uVar5,0);
    }
    uVar5 = 0;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar5;
}

