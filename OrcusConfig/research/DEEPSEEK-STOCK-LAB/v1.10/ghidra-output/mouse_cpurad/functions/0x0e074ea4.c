
void FUN_0e074ea4(undefined4 *param_1,undefined4 param_2)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  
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
  *param_1 = 0;
  puVar3 = DAT_0e074ed4;
  param_1[1] = param_2;
  if ((undefined4 *)puVar3[1] == (undefined4 *)0x0) {
    *puVar3 = param_1;
    puVar3[1] = param_1;
  }
  else {
    *(undefined4 *)puVar3[1] = param_1;
    puVar3[1] = param_1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

