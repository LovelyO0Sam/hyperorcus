
undefined1 FUN_0e07462c(int param_1,int param_2,int param_3)

{
  uint uVar1;
  int iVar2;
  undefined1 uVar3;
  int iVar4;
  byte bVar5;
  int iVar6;
  int iVar7;
  undefined4 uVar8;
  bool bVar9;
  
  iVar2 = DAT_0e0746a8;
  iVar6 = param_1 * 0x12a;
  iVar7 = DAT_0e0746a8 + iVar6;
  if (*(char *)(DAT_0e0746a8 + iVar6) == '\0') {
    uVar3 = 0;
    if ((param_2 != 0) && (param_3 != 0)) {
      uVar8 = 0;
      bVar9 = (bool)isCurrentModePrivileged();
      if (bVar9) {
        uVar8 = getBasePriority();
      }
      bVar9 = (bool)isCurrentModePrivileged();
      if ((bVar9) && (uVar1 = getBasePriority(), uVar1 == 0 || 0x60 < uVar1)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      iVar4 = (short)(ushort)*(byte *)(iVar7 + 2) * 0xc + iVar6 + 0xb + DAT_0e0746a8;
      *(char *)((uint)*(byte *)(iVar7 + 2) * 0xc + iVar6 + DAT_0e0746a8 + 10) = (char)param_3;
      FUN_0e088668(iVar4);
      bVar5 = *(char *)(iVar7 + 2) + 1;
      if (*(byte *)(iVar7 + 4) <= bVar5) {
        bVar5 = 0;
      }
      *(byte *)(iVar7 + 2) = bVar5;
      bVar9 = *(byte *)(iVar7 + 3) == bVar5;
      if (bVar9) {
        bVar5 = 1;
      }
      if (bVar9) {
        *(byte *)(iVar2 + iVar6) = bVar5;
      }
      *(undefined1 *)(param_1 * 0x12a + iVar2 + 1) = 0;
      bVar9 = (bool)isCurrentModePrivileged();
      if (bVar9) {
        setBasePriority(uVar8);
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

