
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e07dba0(undefined4 param_1,int param_2,int param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 local_1c;
  int iStack_18;
  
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
  local_1c = param_1;
  iStack_18 = param_3;
  FUN_0e08589c(param_2);
  if (param_4 == 0 && param_3 == 0) {
    uVar3 = FUN_0e07d9fc(param_2,&local_1c);
  }
  else {
    *(uint *)(param_2 + 0xc) = *(uint *)(param_2 + 0xc) | 8;
    uVar3 = _DAT_0e07dbf8;
    *(undefined4 *)(param_2 + 0x28) = local_1c;
    FUN_0e07e6a8(param_2 + 0x10,uVar3,param_3,param_4,param_1);
    uVar3 = 1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

