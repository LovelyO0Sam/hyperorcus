
void FUN_0e03c3c8(code *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 extraout_r3;
  
  FUN_0e04063c();
  iVar4 = FUN_0e0430f8();
  iVar3 = iRam0e03c3f8;
  *(undefined4 *)(iRam0e03c3f8 + iVar4) = extraout_r3;
  (*param_1)(param_2,param_3,param_4);
  FUN_0e03ce04(*(undefined4 *)(iVar4 + iVar3));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
    setBasePriority(0x20);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e03d530(extraout_r1);
  FUN_0e0414c4(DAT_0e03c41c);
  do {
    FUN_0e0423c4();
  } while( true );
}

