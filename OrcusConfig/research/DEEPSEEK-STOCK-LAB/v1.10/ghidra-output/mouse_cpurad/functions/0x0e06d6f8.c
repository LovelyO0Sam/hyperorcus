
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e06d6f8(void)

{
  longlong lVar1;
  int iVar2;
  int extraout_r1;
  undefined8 uVar3;
  
  iVar2 = FUN_0e08046a(DAT_0e06d718);
  if (iVar2 == 0) {
    FUN_0e080470(DAT_0e06d718,1);
    lVar1 = (ulonglong)(uint)(extraout_r1 * 1000) * 0x7a12 + 999;
    uVar3 = FUN_0e0682a8((int)lVar1,(int)((ulonglong)lVar1 >> 0x20),1000,0);
    FUN_0e07dba0(_DAT_0e06d208 + -0xb0,_DAT_0e06d208,(int)uVar3,(int)((ulonglong)uVar3 >> 0x20));
    return;
  }
  return;
}

