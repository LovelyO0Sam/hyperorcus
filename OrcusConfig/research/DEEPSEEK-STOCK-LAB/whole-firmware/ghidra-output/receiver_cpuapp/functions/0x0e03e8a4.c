
void FUN_0e03e8a4(int *param_1,uint param_2,int param_3)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  undefined8 uVar4;
  uint local_1c;
  int iStack_18;
  
  local_1c = param_2;
  iStack_18 = param_3;
  uVar4 = FUN_0e03e3a0(param_2);
  uVar1 = (uint)((ulonglong)uVar4 >> 0x20);
  iVar2 = *param_1;
  if (((int)uVar4 != 0) &&
     (uVar4 = FUN_0e03e388(uVar1), iVar2 = (int)((ulonglong)uVar4 >> 0x20), (int)uVar4 == 0)) {
    uVar4 = FUN_0e03e370(uVar1);
    iVar2 = (short)uVar4 * 4;
    *(undefined4 *)((int)((ulonglong)uVar4 >> 0x20) + iVar2 + 0x100) = 0;
    iVar2 = *param_1 + iVar2;
    *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) | 1;
    if (param_3 != 0) {
      *(int *)(*param_1 + 0x334) = 1 << ((uint)uVar4 & 0xff);
    }
    return;
  }
  if (-1 < *(int *)(iVar2 + 0x334) << 0xc) {
    *(undefined4 *)(iVar2 + 0x334) = 0x80000;
  }
  iVar2 = FUN_0e03e31c(uVar1);
  uVar3 = (*(ushort *)(DAT_0e03e948 + (iVar2 + 8) * 2) & 0x1f) >> 2;
  if (uVar3 == 4) {
    iVar2 = 3;
  }
  else if (uVar3 == 5) {
    iVar2 = 2;
  }
  else {
    local_1c = uVar1;
    iVar2 = FUN_0e03e2fc(&local_1c);
    iVar2 = (*(uint *)(iVar2 + 0xc) >> (local_1c & 0xff) & 1) + 2;
  }
  FUN_0e0428c8(uVar1,iVar2);
  return;
}

