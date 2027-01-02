
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e07db94(int param_1,undefined4 param_2,int param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 uStack_14;
  int iStack_10;
  
  uVar3 = DAT_0e07db9c;
  uStack_14 = DAT_0e07db9c;
  uVar4 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar4 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if ((*(uint *)(param_1 + 0xc) & 0x1e) == 0) {
    iStack_10 = param_3;
    if (param_4 == 0 && param_3 == 0) {
      uVar3 = FUN_0e07d9fc(param_1,&uStack_14);
    }
    else {
      *(uint *)(param_1 + 0xc) = *(uint *)(param_1 + 0xc) | 8;
      *(undefined4 *)(param_1 + 0x28) = uVar3;
      FUN_0e07e6a8(param_1 + 0x10,_DAT_0e07db90,param_3,param_4,uVar3);
      uVar3 = 1;
    }
  }
  else {
    uVar3 = 0;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

