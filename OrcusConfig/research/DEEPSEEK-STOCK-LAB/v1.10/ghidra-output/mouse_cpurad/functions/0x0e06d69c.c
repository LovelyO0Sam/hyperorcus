
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e06d69c(void)

{
  longlong lVar1;
  int iVar2;
  uint uVar3;
  undefined8 uVar4;
  
  iVar2 = FUN_0e08046a(DAT_0e06d6e8);
  if (iVar2 != 0) {
    return;
  }
  if (*(int *)(DAT_0e06d6ec + 0xff4) == DAT_0e06d6f0) {
    uVar3 = 1;
  }
  else {
    iVar2 = thunk_FUN_23003f48();
    if (iVar2 == 8) {
      uVar3 = (uint)*(ushort *)((uint)*(byte *)(DAT_0e06d6f4 + 4) * 0xe9 + DAT_0e06d6f4 + 0x10);
      if (uVar3 == 0xffff) {
        return;
      }
      if (uVar3 == 0) {
        FUN_0e07dba0(_DAT_0e06d50c + -0xb0,_DAT_0e06d50c,0,0);
        return;
      }
    }
    else {
      uVar3 = 0x1e;
    }
  }
  lVar1 = (ulonglong)(uVar3 * 1000) * 0x7a12 + 999;
  uVar4 = FUN_0e0682a8((int)lVar1,(int)((ulonglong)lVar1 >> 0x20),1000,0);
  FUN_0e07dba0(_DAT_0e06d208 + -0xb0,_DAT_0e06d208,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
  return;
}

