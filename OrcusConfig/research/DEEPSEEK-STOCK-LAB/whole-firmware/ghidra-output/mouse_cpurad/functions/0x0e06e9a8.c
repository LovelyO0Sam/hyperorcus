
undefined4 FUN_0e06e9a8(int param_1,int param_2,uint param_3)

{
  byte bVar1;
  bool bVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  
  iVar3 = DAT_0e06ea38;
  if ((param_2 != 0) && (param_3 != 0)) {
    iVar6 = param_1 * 0x280;
    iVar5 = DAT_0e06ea38 + iVar6;
    if (*(char *)(DAT_0e06ea38 + iVar6) == '\0') {
      if (*(byte *)(iVar5 + 5) <= param_3) {
        return 0;
      }
      uVar7 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar7 = getBasePriority();
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if ((bVar2) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e0885fc((short)(ushort)*(byte *)(iVar5 + 2) * 0x19 + iVar6 + 0xe + DAT_0e06ea38);
      bVar1 = *(byte *)(iVar5 + 2);
      uVar4 = bVar1 + 1 & 0xff;
      if (*(byte *)(iVar5 + 4) <= uVar4) {
        uVar4 = 0;
      }
      *(char *)(iVar5 + 2) = (char)uVar4;
      if (*(byte *)(iVar5 + 3) == uVar4) {
        *(undefined1 *)(iVar3 + iVar6) = 1;
      }
      *(char *)((uint)bVar1 * 0x19 + iVar6 + iVar3 + 0xc) = (char)param_3;
      *(undefined1 *)(param_1 * 0x280 + iVar3 + 1) = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      return 1;
    }
  }
  return 0;
}

