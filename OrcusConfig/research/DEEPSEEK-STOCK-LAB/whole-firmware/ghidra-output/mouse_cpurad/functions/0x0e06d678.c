
void FUN_0e06d678(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int extraout_r2;
  undefined4 in_r3;
  undefined8 uVar4;
  
  uVar4 = FUN_0e0803fe(DAT_0e06d6c4);
  uVar2 = (undefined4)((ulonglong)uVar4 >> 0x20);
  if ((int)uVar4 != 0) {
    return;
  }
  iVar3 = *(int *)(DAT_0e06d6c8 + 0xff4);
  if (iVar3 == DAT_0e06d6cc) {
    uVar1 = 1;
  }
  else {
    uVar4 = thunk_FUN_23003f48();
    uVar2 = (undefined4)((ulonglong)uVar4 >> 0x20);
    if ((int)uVar4 == 8) {
      if (*(short *)((uint)*(byte *)(DAT_0e06d6d0 + 4) * 0xe9 + DAT_0e06d6d0 + 0x10) == -1) {
        return;
      }
      FUN_0e06d4c4();
      return;
    }
    uVar1 = 0x1e;
    iVar3 = extraout_r2;
  }
  FUN_0e06d1a0(uVar1,uVar2,iVar3,in_r3);
  return;
}

