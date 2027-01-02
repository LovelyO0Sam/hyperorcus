
void FUN_0e0bd236(int param_1)

{
  int iVar1;
  undefined8 uVar2;
  
  uVar2 = FUN_0e0bd0bc();
  iVar1 = (int)((ulonglong)uVar2 >> 0x20);
  if (-1 < (int)((uint)*(ushort *)(param_1 + (iVar1 + (int)uVar2) * 8 + 2) << 0x1f)) {
    FUN_0e0bd14e(param_1);
    uVar2 = FUN_0e0bd0bc(param_1,iVar1);
    FUN_0e0bd1d6(param_1,(int)((ulonglong)uVar2 >> 0x20),iVar1 + (int)uVar2);
  }
  if (-1 < (int)((uint)*(ushort *)
                        (param_1 + (iVar1 - (uint)*(ushort *)(param_1 + iVar1 * 8)) * 8 + 2) << 0x1f
                )) {
    FUN_0e0bd14e(param_1);
    FUN_0e0bd1d6(param_1,iVar1 - (uint)*(ushort *)(param_1 + iVar1 * 8),iVar1);
    iVar1 = iVar1 - (uint)*(ushort *)(param_1 + iVar1 * 8);
  }
  FUN_0e0bd0c6(param_1,iVar1);
  return;
}

