
undefined1 FUN_0e08d65c(int param_1,int param_2,int param_3)

{
  uint uVar1;
  int iVar2;
  undefined1 uVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  bool bVar8;
  
  iVar2 = DAT_0e08d6cc;
  iVar6 = param_1 * 0x12a;
  iVar5 = DAT_0e08d6cc + iVar6;
  if (*(char *)(DAT_0e08d6cc + iVar6) == '\0') {
    uVar3 = 0;
    if ((param_2 != 0) && (param_3 != 0)) {
      uVar7 = 0;
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        uVar7 = getBasePriority();
      }
      bVar8 = (bool)isCurrentModePrivileged();
      if ((bVar8) && (uVar1 = getBasePriority(), uVar1 == 0 || 0x60 < uVar1)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      thunk_FUN_0e088668((short)(ushort)*(byte *)(iVar5 + 2) * 0xc + iVar6 + 10 + DAT_0e08d6cc);
      bVar4 = *(char *)(iVar5 + 2) + 1;
      if (*(byte *)(iVar5 + 4) <= bVar4) {
        bVar4 = 0;
      }
      *(byte *)(iVar5 + 2) = bVar4;
      bVar8 = *(byte *)(iVar5 + 3) == bVar4;
      if (bVar8) {
        bVar4 = 1;
      }
      if (bVar8) {
        *(byte *)(iVar2 + iVar6) = bVar4;
      }
      *(undefined1 *)(param_1 * 0x12a + iVar2 + 1) = 0;
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar3 = 1;
    }
  }
  else {
    uVar3 = 0;
  }
  return uVar3;
}

