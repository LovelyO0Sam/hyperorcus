
void FUN_0e08154e(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  uint uVar3;
  undefined4 uVar4;
  
  uVar3 = *(uint *)(*(int *)(param_1 + 0xc) + 0xc);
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
  FUN_0e0808ba(param_1,*(undefined4 *)(*(int *)(param_1 + 0xc) + 0xc),
               ((param_2 + -1 + uVar3) / uVar3) * uVar3,*(int *)(param_1 + 0xc),param_4);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

