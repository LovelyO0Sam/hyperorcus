
void FUN_0e07df70(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                 undefined4 param_5,undefined4 param_6)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 extraout_r1;
  undefined4 uVar4;
  
  iVar3 = DAT_0e07dfac;
  *DAT_0e07dfb0 = *(undefined4 *)(DAT_0e07dfac + 8);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar4 = *(undefined4 *)(iVar3 + 8);
  FUN_0e085a16(uVar4,param_3);
  FUN_0e07ddd4(uVar4,extraout_r1,param_5,param_6);
  FUN_0e07dcc8(param_2);
  return;
}

