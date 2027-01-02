
void FUN_0e0807d8(int *param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  undefined8 uVar4;
  
  if (param_2 == 0) {
    return;
  }
  iVar1 = *param_1;
  uVar2 = (param_2 + -4) - iVar1;
  iVar3 = (uVar2 & 0xfffffff8) + iVar1;
  *(ushort *)(iVar3 + 2) = *(ushort *)(iVar3 + 2) & 0xfffe;
  uVar4 = FUN_0e0805fc(iVar1,uVar2 >> 3);
  iVar3 = (int)((ulonglong)uVar4 >> 0x20);
  if (-1 < (int)((uint)*(ushort *)(iVar1 + (iVar3 + (int)uVar4) * 8 + 2) << 0x1f)) {
    FUN_0e08068e(iVar1);
    uVar4 = FUN_0e0805fc(iVar1,iVar3);
    FUN_0e080716(iVar1,(int)((ulonglong)uVar4 >> 0x20),iVar3 + (int)uVar4);
  }
  if (-1 < (int)((uint)*(ushort *)(iVar1 + (iVar3 - (uint)*(ushort *)(iVar1 + iVar3 * 8)) * 8 + 2)
                << 0x1f)) {
    FUN_0e08068e(iVar1);
    FUN_0e080716(iVar1,iVar3 - (uint)*(ushort *)(iVar1 + iVar3 * 8),iVar3);
    iVar3 = iVar3 - (uint)*(ushort *)(iVar1 + iVar3 * 8);
  }
  FUN_0e080606(iVar1,iVar3);
  return;
}

