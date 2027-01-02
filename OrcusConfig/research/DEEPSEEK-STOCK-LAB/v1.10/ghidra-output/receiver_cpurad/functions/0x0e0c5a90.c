
undefined4 FUN_0e0c5a90(int param_1,int param_2,int param_3)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  bool bVar8;
  
  iVar2 = DAT_0e0c5b14;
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
    iVar5 = param_1 * 0x280;
    iVar6 = DAT_0e0c5b14 + iVar5;
    if (*(char *)(DAT_0e0c5b14 + iVar5) == '\0') {
      iVar3 = (short)(ushort)*(byte *)(iVar6 + 2) * 0x19 + iVar5 + 0xd + DAT_0e0c5b14;
      *(char *)((uint)*(byte *)(iVar6 + 2) * 0x19 + iVar5 + DAT_0e0c5b14 + 0xc) = (char)param_3;
      thunk_FUN_0e0c27fa(iVar3);
      bVar4 = *(char *)(iVar6 + 2) + 1;
      if (*(byte *)(iVar6 + 4) <= bVar4) {
        bVar4 = 0;
      }
      *(byte *)(iVar6 + 2) = bVar4;
      bVar8 = *(byte *)(iVar6 + 3) == bVar4;
      if (bVar8) {
        bVar4 = 1;
      }
      if (bVar8) {
        *(byte *)(iVar2 + iVar5) = bVar4;
      }
      *(undefined1 *)(param_1 * 0x280 + iVar2 + 1) = 0;
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      return 1;
    }
    bVar8 = (bool)isCurrentModePrivileged();
    if (bVar8) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  return 0;
}

