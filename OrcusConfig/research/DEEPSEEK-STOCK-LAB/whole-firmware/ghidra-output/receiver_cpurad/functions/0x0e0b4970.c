
undefined4 FUN_0e0b4970(int param_1,int param_2,undefined1 *param_3)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  
  iVar3 = DAT_0e0b49fc;
  if ((param_2 != 0) && (param_3 != (undefined1 *)0x0)) {
    uVar7 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar7 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar5 = param_1 * 0x280;
    iVar6 = DAT_0e0b49fc + iVar5;
    if (*(char *)(iVar6 + 1) == '\0') {
      *param_3 = *(undefined1 *)((uint)*(byte *)(iVar6 + 3) * 0x19 + iVar5 + DAT_0e0b49fc + 0xc);
      FUN_0e0c27fa(param_2,(short)(ushort)*(byte *)(iVar6 + 3) * 0x19 + iVar5 + 0xd + iVar3);
      bVar4 = *(char *)(iVar6 + 3) + 1;
      if (*(byte *)(iVar6 + 4) <= bVar4) {
        bVar4 = 0;
      }
      *(byte *)(iVar6 + 3) = bVar4;
      if (*(byte *)(iVar6 + 2) == bVar4) {
        *(undefined1 *)(iVar6 + 1) = 1;
      }
      *(undefined1 *)(iVar3 + param_1 * 0x280) = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      return 1;
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  return 0;
}

