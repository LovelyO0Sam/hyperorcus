
undefined4 FUN_23001bc0(int param_1,int param_2,uint param_3)

{
  uint uVar1;
  int iVar2;
  byte bVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  bool bVar7;
  
  iVar2 = DAT_23001c4c;
  if ((param_2 != 0) && (param_3 != 0)) {
    uVar6 = 0;
    bVar7 = (bool)isCurrentModePrivileged();
    if (bVar7) {
      uVar6 = getBasePriority();
    }
    bVar7 = (bool)isCurrentModePrivileged();
    if ((bVar7) && (uVar1 = getBasePriority(), uVar1 == 0 || 0x60 < uVar1)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar5 = param_1 * 0x280;
    iVar4 = DAT_23001c4c + iVar5;
    if (*(char *)(DAT_23001c4c + iVar5) == '\0') {
      if (param_3 < *(byte *)(iVar4 + 5)) {
        thunk_FUN_0e0c27fa((short)(ushort)*(byte *)(iVar4 + 2) * 0x19 + iVar5 + 0xe + DAT_23001c4c);
        *(char *)((uint)*(byte *)(iVar4 + 2) * 0x19 + iVar5 + iVar2 + 0xc) = (char)param_3;
        bVar3 = *(char *)(iVar4 + 2) + 1;
        if (*(byte *)(iVar4 + 4) <= bVar3) {
          bVar3 = 0;
        }
        *(byte *)(iVar4 + 2) = bVar3;
        bVar7 = *(byte *)(iVar4 + 3) == bVar3;
        if (bVar7) {
          bVar3 = 1;
        }
        if (bVar7) {
          *(byte *)(iVar2 + iVar5) = bVar3;
        }
        *(undefined1 *)(param_1 * 0x280 + iVar2 + 1) = 0;
        bVar7 = (bool)isCurrentModePrivileged();
        if (bVar7) {
          setBasePriority(uVar6);
        }
        InstructionSynchronizationBarrier(0xf);
        return 1;
      }
    }
    else {
      bVar7 = (bool)isCurrentModePrivileged();
      if (bVar7) {
        setBasePriority(uVar6);
      }
      InstructionSynchronizationBarrier(0xf);
    }
  }
  return 0;
}

