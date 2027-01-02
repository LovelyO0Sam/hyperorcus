
undefined4 FUN_0e06d0cc(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 extraout_r2;
  undefined4 in_r3;
  undefined8 uVar3;
  
  iVar1 = FUN_0e08539e(DAT_0e06d0ec);
  if ((iVar1 == 0) || (uVar3 = FUN_0e08539e(DAT_0e06d0ec), (int)uVar3 == 0)) {
    return 0;
  }
  uVar2 = FUN_0e08539e(DAT_0e06d0ec,(int)((ulonglong)uVar3 >> 0x20),extraout_r2,in_r3);
  return uVar2;
}

