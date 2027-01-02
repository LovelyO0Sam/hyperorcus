
void FUN_0e0746fc(code *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 extraout_r3;
  
  FUN_0e07e364();
  iVar4 = FUN_0e088740();
  iVar3 = iRam0e07472c;
  *(undefined4 *)(iRam0e07472c + iVar4) = extraout_r3;
  (*param_1)(param_2,param_3,param_4);
  FUN_0e07572c(*(undefined4 *)(iVar4 + iVar3));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e07646c(extraout_r1);
  FUN_0e08099c(DAT_0e074750);
  do {
    FUN_0e081312();
  } while( true );
}

