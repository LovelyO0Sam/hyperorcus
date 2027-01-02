
void FUN_0e0c0a94(int param_1,int param_2,int param_3,int param_4)

{
  char cVar1;
  bool bVar2;
  ushort uVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  uint *puVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  uint uVar12;
  undefined8 uVar13;
  
  cVar1 = *(char *)(param_2 + 0x18);
  iVar11 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  iVar7 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  uVar13 = FUN_0e0c026c();
  puVar8 = (uint *)uVar13;
  uVar9 = *puVar8;
  uVar10 = (uint)((ulonglong)uVar13 >> 0x20) & 0x7f;
  uVar12 = uVar10 + (~(int)cVar1 >> 0x1f) * -0x10;
  iVar6 = 1 << (uVar12 & 0xff);
  if ((*(byte *)(iVar11 + 0x36a) & 0x10) == 0) {
    iVar4 = FUN_0e0c27b4(iVar11 + 0x9c,iVar6,*(byte *)(iVar11 + 0x36a) & 0x10,0,0,0);
    if (iVar4 != 0) {
      if (param_3 != 0) {
        *puVar8 = uVar9 | 0x200000;
      }
      puVar8 = (uint *)(iVar11 + (uVar12 >> 5) * 4 + 0xa8);
      *puVar8 = *puVar8 & ~(1 << (uVar12 & 0x1f));
      return;
    }
    if (*(char *)(param_2 + 0x18) < '\0') {
      if (param_3 == 0) {
        uVar9 = uVar9 | 0x8000000;
      }
      else {
        uVar9 = uVar9 | 0x8200000;
      }
      if (((int)(uVar9 << 0xe) < 0) && ((int)uVar9 < 0)) {
        uVar9 = uVar9 | 0x40000000;
      }
      *puVar8 = uVar9;
    }
    else {
      uVar5 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar5 = getBasePriority();
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if ((bVar2) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      uVar3 = (ushort)(1 << uVar10);
      *(ushort *)(iVar11 + 0x33c) = *(ushort *)(iVar11 + 0x33c) | uVar3;
      if (param_3 != 0) {
        *(ushort *)(iVar11 + 0x33e) = uVar3 | *(ushort *)(iVar11 + 0x33e);
      }
      *(uint *)(iVar7 + 0x804) = *(uint *)(iVar7 + 0x804) | 0x200;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        setBasePriority(uVar5);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    if (param_4 != 0) {
      FUN_0e0c27b4(iVar11 + 0x9c,iVar6,0,param_4,0xc35,0);
    }
  }
  else {
    iVar6 = iVar11 + (short)uVar10 * 4;
    if (cVar1 < 0) {
      uVar9 = *(uint *)(iVar6 + 0x124) & 0x7fffffff;
      if (param_3 == 0) {
        uVar9 = uVar9 | 0x8000000;
      }
      else {
        uVar9 = uVar9 | 0x8200000;
      }
      *(uint *)(iVar6 + 0x124) = uVar9;
      *(ushort *)(iVar11 + 0x342) =
           (ushort)(1 << ((uVar9 & 0x3ffffff) >> 0x16)) | *(ushort *)(iVar11 + 0x342);
    }
    else {
      uVar9 = *(uint *)(iVar6 + 0x1e4) & 0x7fffffff;
      if (param_3 == 0) {
        uVar9 = uVar9 | 0x8000000;
      }
      else {
        uVar9 = uVar9 | 0x200000;
      }
      *(uint *)(iVar6 + 0x1e4) = uVar9;
    }
    thunk_FUN_0e0c279a(iVar11 + 0x9c);
  }
  FUN_0e0bfa26(param_2,0);
  return;
}

