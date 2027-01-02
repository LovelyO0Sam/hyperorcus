
void FUN_0e0b4a48(code *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 extraout_r3;
  
  FUN_0e0bc2f4();
  iVar4 = FUN_0e0c292c();
  iVar3 = iRam0e0b4a78;
  *(undefined4 *)(iRam0e0b4a78 + iVar4) = extraout_r3;
  (*param_1)(param_2,param_3,param_4);
  FUN_0e0b5654(*(undefined4 *)(iVar4 + iVar3));
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0b5f98(extraout_r1);
  FUN_0e0bd45c(DAT_0e0b4a9c);
  do {
    FUN_0e0be5f8();
  } while( true );
}

