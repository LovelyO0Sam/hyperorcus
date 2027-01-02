
void FUN_0e074d08(int param_1)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  int *piVar5;
  undefined4 uVar6;
  
  puVar4 = DAT_0e074d48;
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  for (piVar5 = (int *)*DAT_0e074d44; piVar5 != (int *)0x0; piVar5 = (int *)*piVar5) {
    puVar3 = piVar5 + 2;
    if (param_1 != 0) {
      puVar3 = piVar5 + 1;
    }
    if ((code *)*puVar3 != (code *)0x0) {
      (*(code *)*puVar3)(*(undefined1 *)*puVar4);
    }
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

